#!/usr/bin/env python3
"""Fetch daily public context series; no same-session close is used as an intraday feature."""
from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import yfinance as yf

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "raw" / "context"
SYMBOLS = {
    "^INDIAVIX": "india_vix",
    "^GSPC": "sp500",
    "^IXIC": "nasdaq",
    "USDINR=X": "usdinr",
    "CL=F": "crude",
}


def fetch_context(output_dir: Path = OUT) -> pd.DataFrame:
    output_dir.mkdir(parents=True, exist_ok=True)
    frames = []
    failures = {}
    for ticker, name in SYMBOLS.items():
        try:
            raw = yf.download(ticker, start="2017-01-01", auto_adjust=False, progress=False, threads=False)
            if raw is None or raw.empty:
                raise ValueError("empty history")
            close = raw["Close"]
            if isinstance(close, pd.DataFrame):
                close = close.iloc[:, 0]
            frame = pd.DataFrame({"date": pd.to_datetime(close.index).tz_localize(None).normalize(), "symbol": name, "close": pd.to_numeric(close, errors="coerce").to_numpy()})
            frame = frame.dropna(subset=["date", "close"]).drop_duplicates(["date"], keep="last")
            if frame.empty:
                raise ValueError("no valid close observations")
            frames.append(frame)
            print(f"CONTEXT_READY {name}: {len(frame)} rows")
        except Exception as exc:
            failures[name] = type(exc).__name__ + ": " + str(exc)[:160]
            print(f"CONTEXT_UNAVAILABLE {name}: {failures[name]}")
    if not frames:
        raise RuntimeError("No public context series could be downloaded.")
    result = pd.concat(frames, ignore_index=True).sort_values(["date", "symbol"])
    result.to_csv(output_dir / "daily_context.csv", index=False)
    manifest = {
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "source": "Yahoo Finance via yfinance; diagnostic public-source series, not exchange-certified",
        "symbols_requested": SYMBOLS,
        "symbols_available": sorted(result["symbol"].unique().tolist()),
        "failures": failures,
        "lookahead_policy": "All features are shifted by one observed source session before joining to NIFTY session dates.",
    }
    (output_dir / "daily_context_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return result


if __name__ == "__main__":
    try:
        fetch_context()
    except Exception as exc:
        print("CONTEXT_FETCH_ERROR:", type(exc).__name__, str(exc)[:300], file=sys.stderr)
        raise SystemExit(2)
