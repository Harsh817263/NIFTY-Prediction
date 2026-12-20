#!/usr/bin/env python3
"""Diagnostic cross-check of the NIFTY 10:00 anchor against a second published archive.

The secondary publisher's underlying market-data provider is not independently verified.
This audit can identify discrepancies; it cannot by itself pass the official source gate.
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
from typing import Any

import pandas as pd
import requests

try:
    from .research_core import load_minute_files
except ImportError:  # direct execution as `python scripts/audit_trademarkk_anchor.py`
    from research_core import load_minute_files

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "data" / "cache" / "trademarkk"
OUT = ROOT / "data" / "reconciliation"
REVISION = "92e0288"
URL = f"https://huggingface.co/datasets/thetrademarkk/india-index-options-1m/resolve/{REVISION}/index/NIFTY.parquet"
EXPECTED_SHA256 = "613864738250107807354c17c7092986960220ac3062b830c65cc5f9ec16fcf7"
ANCHOR_START = pd.Timestamp("10:00:00").time()
ANCHOR_END = pd.Timestamp("10:03:00").time()
IST = "Asia/Kolkata"


def fetch_independent_file(force: bool = False) -> tuple[Path, dict[str, Any]]:
    CACHE.mkdir(parents=True, exist_ok=True)
    path = CACHE / "NIFTY.parquet"
    payload = path.read_bytes() if path.exists() and not force else b""
    if payload and hashlib.sha256(payload).hexdigest() != EXPECTED_SHA256:
        payload = b""
    downloaded = False
    if not payload:
        response = requests.get(URL, timeout=(15, 180), headers={"User-Agent": "NIFTY-Research-Audit/1.0"})
        response.raise_for_status()
        payload = response.content
        actual = hashlib.sha256(payload).hexdigest()
        if actual != EXPECTED_SHA256:
            raise ValueError(f"Independent parquet SHA-256 mismatch: expected {EXPECTED_SHA256}, got {actual}")
        temp = path.with_suffix(".parquet.tmp")
        temp.write_bytes(payload)
        temp.replace(path)
        downloaded = True
    manifest = {
        "dataset": "thetrademarkk/india-index-options-1m",
        "revision": REVISION,
        "source_url": URL,
        "sha256": hashlib.sha256(payload).hexdigest(),
        "bytes": len(payload),
        "downloaded_this_run": downloaded,
        "license": "CC-BY-NC-4.0",
        "underlying_provider_lineage_independently_verified": False,
    }
    return path, manifest


def canonical_independent(path: Path) -> pd.DataFrame:
    frame = pd.read_parquet(path)
    required = {"timestamp", "open", "symbol"}
    missing = required - set(frame.columns)
    if missing:
        raise ValueError("Independent NIFTY file missing columns: " + ", ".join(sorted(missing)))
    frame = frame.loc[frame["symbol"].astype(str).str.upper().eq("NIFTY")].copy()
    ts = pd.to_datetime(frame["timestamp"], errors="coerce")
    if ts.dt.tz is None:
        ts = ts.dt.tz_localize(IST, ambiguous="NaT", nonexistent="NaT")
    else:
        ts = ts.dt.tz_convert(IST)
    frame["timestamp"] = ts
    frame["open"] = pd.to_numeric(frame["open"], errors="coerce")
    return frame.dropna(subset=["timestamp", "open"])[["timestamp", "open"]]


def _daily_anchor(frame: pd.DataFrame, prefix: str) -> pd.DataFrame:
    data = frame.copy()
    data["timestamp"] = pd.to_datetime(data["timestamp"], errors="coerce")
    if data["timestamp"].dt.tz is None:
        data["timestamp"] = data["timestamp"].dt.tz_localize(IST, ambiguous="NaT", nonexistent="NaT")
    else:
        data["timestamp"] = data["timestamp"].dt.tz_convert(IST)
    data["open"] = pd.to_numeric(data["open"], errors="coerce")
    data = data.dropna(subset=["timestamp", "open"]).sort_values("timestamp")
    clock = data["timestamp"].dt.time
    data = data.loc[(clock >= ANCHOR_START) & (clock <= ANCHOR_END)].copy()
    if data.empty:
        return pd.DataFrame(columns=["session_date", f"{prefix}_timestamp", f"{prefix}_anchor_open"])
    data["session_date"] = data["timestamp"].dt.date
    data = data.groupby("session_date", sort=True).first().reset_index()
    return data[["session_date", "timestamp", "open"]].rename(
        columns={"timestamp": f"{prefix}_timestamp", "open": f"{prefix}_anchor_open"}
    )


def compare_anchor(primary: pd.DataFrame, independent: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, Any]]:
    left = _daily_anchor(primary, "primary")
    right = _daily_anchor(independent, "independent")
    merged = left.merge(right, on="session_date", how="inner", validate="one_to_one")
    if merged.empty:
        diff = pd.Series(dtype=float)
    else:
        diff = (merged["primary_anchor_open"] - merged["independent_anchor_open"]).abs()
        merged["absolute_anchor_difference_points"] = diff
        merged["timestamp_exact_match"] = merged["primary_timestamp"].eq(merged["independent_timestamp"])
    report = {
        "status": "NO_OVERLAP" if merged.empty else "DIAGNOSTIC_ONLY",
        "primary_anchor_sessions": int(len(left)),
        "independent_anchor_sessions": int(len(right)),
        "matched_sessions": int(len(merged)),
        "timestamp_exact_matches": int(merged["timestamp_exact_match"].sum()) if len(merged) else 0,
        "anchor_mismatches_over_1_point": int((diff > 1.0).sum()) if len(diff) else 0,
        "median_absolute_difference_points": float(diff.median()) if len(diff) else None,
        "p95_absolute_difference_points": float(diff.quantile(0.95)) if len(diff) else None,
        "max_absolute_difference_points": float(diff.max()) if len(diff) else None,
        "underlying_provider_lineage_independently_verified": False,
        "official_source_gate": "NOT_PASSED",
    }
    return merged, report


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    try:
        files = sorted((ROOT / "data" / "raw" / "nifty50").glob("*.csv"))
        if not files:
            raise FileNotFoundError("No primary minute CSV files found in data/raw/nifty50")
        primary, primary_quality = load_minute_files(files)
        path, manifest = fetch_independent_file(os.getenv("FORCE_REFRESH", "").casefold() == "true")
        independent = canonical_independent(path)
        rows, report = compare_anchor(primary, independent)
        report.update({
            "generated_utc": pd.Timestamp.now(tz="UTC").isoformat(),
            "dataset_manifest": manifest,
            "primary_quality": primary_quality,
            "independent_first_timestamp": independent["timestamp"].min().isoformat() if len(independent) else None,
            "independent_last_timestamp": independent["timestamp"].max().isoformat() if len(independent) else None,
            "note": "Second-published archive is diagnostic only; source lineage is not independently established.",
        })
        rows.to_csv(OUT / "trademarkk_10am_anchor_comparison.csv", index=False)
        (OUT / "trademarkk_10am_anchor_report.json").write_text(json.dumps(report, indent=2, default=str) + "\n", encoding="utf-8")
        print("TRADEMARKK_10AM_ANCHOR_AUDIT:", json.dumps(report, default=str))
        return 0
    except Exception as exc:
        print("TRADEMARKK_10AM_ANCHOR_AUDIT_ERROR:", type(exc).__name__, str(exc)[:400])
        return 2


if __name__ == "__main__":
    raise SystemExit(main())

# CI trigger: rerun the public-data anchor and secondary-source audit after the latest research fixes.
