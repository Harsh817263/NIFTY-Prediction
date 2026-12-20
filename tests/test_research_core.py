from __future__ import annotations

import pandas as pd

from scripts.research_core import (
    _parse_timestamp_column, load_minute_files, daily_aggregates, construct_weekly_table, apply_official_daily_closes,
    evaluate_selective_threshold, _calculate_features, FEATURE_COLUMNS,
)


def _synthetic_minutes(start="2019-02-13", end="2019-03-01"):
    dates = pd.bdate_range(start=start, end=end)
    rows = []
    for day_index, session_date in enumerate(dates):
        stamps = pd.date_range(
            session_date.replace(hour=9, minute=15),
            session_date.replace(hour=15, minute=29),
            freq="min",
            tz="Asia/Kolkata",
        )
        base = 10000.0 + day_index * 20.0
        for stamp in stamps:
            open_price = base
            close_price = base + 1.0
            if stamp.strftime("%H:%M") == "10:00":
                open_price = base + 5.0
                close_price = base + 25.0  # must not be used as the 10:00 reference
            if stamp.strftime("%H:%M") == "15:28":
                close_price = base + 8.0
            if stamp.strftime("%H:%M") == "15:29":
                close_price = base + 10.0
            high = max(open_price, close_price) + 1.0
            low = min(open_price, close_price) - 1.0
            rows.append({
                "timestamp": stamp,
                "open": open_price,
                "high": high,
                "low": low,
                "close": close_price,
                "source_file": "synthetic",
                "session_date": stamp.date(),
                "clock_time": stamp.time(),
            })
    return pd.DataFrame(rows)


def test_naive_timestamps_are_interpreted_as_ist_and_aware_are_converted():
    values = pd.Series(["2025-01-01 10:00:00", "2025-01-01T04:30:00Z"])
    parsed = _parse_timestamp_column(values)
    assert str(parsed.iloc[0].tz) == "Asia/Kolkata"
    assert parsed.iloc[0].hour == 10
    assert parsed.iloc[1].hour == 10
    assert parsed.iloc[0] == parsed.iloc[1]


def test_load_minute_files_deduplicates_identical_timestamps(tmp_path):
    path = tmp_path / "mini.csv"
    path.write_text(
        "Timestamp,Open,High,Low,Close\n"
        "2025-01-06 09:15:00,100,101,99,100.5\n"
        "2025-01-06 09:16:00,100.5,102,100,101.5\n"
        "2025-01-06 09:16:00,100.5,102,100,101.5\n",
        encoding="utf-8",
    )
    data, quality = load_minute_files([path])
    assert len(data) == 2
    assert quality["duplicate_timestamp_rows"] == 2
    assert quality["conflicting_duplicate_timestamp_groups"] == 0
    assert data["timestamp"].dt.tz is not None


def test_weekly_target_uses_anchor_open_and_last_close_bar():
    minutes = _synthetic_minutes()
    daily = daily_aggregates(minutes)
    cycles, calendar, report = construct_weekly_table(minutes, daily)
    row = cycles.loc[cycles["expiry_date"].eq(pd.Timestamp("2019-02-21"))].iloc[0]
    anchor = minutes.loc[
        minutes["timestamp"].eq(pd.Timestamp("2019-02-15 10:00:00", tz="Asia/Kolkata"))
    ].iloc[0]
    expiry_close = minutes.loc[
        minutes["timestamp"].eq(pd.Timestamp("2019-02-21 15:29:00", tz="Asia/Kolkata"))
    ].iloc[0]
    assert row["anchor_price"] == anchor["open"]
    assert row["anchor_price"] != anchor["close"]
    assert row["expiry_close"] == expiry_close["close"]
    assert row["label"] == "UP"
    assert bool(row["confirmatory_eligible"]) is False
    assert report["calendar_warning"]
    assert not calendar["calendar_verified"].any()


def test_target_return_sign_is_close_over_anchor_minus_one():
    minutes = _synthetic_minutes()
    daily = daily_aggregates(minutes)
    cycles, _, _ = construct_weekly_table(minutes, daily)
    row = cycles.loc[cycles["expiry_date"].eq(pd.Timestamp("2019-02-21"))].iloc[0]
    expected = row["expiry_close"] / row["anchor_price"] - 1.0
    assert abs(row["return_pct"] - expected) < 1e-12
    assert (row["label"] == "UP") == (expected > 0)
    assert (row["label"] == "DOWN") == (expected < 0)


def test_daily_aggregates_counts_equal_close_run_without_off_by_one():
    stamps = pd.date_range("2025-01-06 09:15:00", periods=3, freq="min", tz="Asia/Kolkata")
    frame = pd.DataFrame({
        "timestamp": stamps,
        "open": [100.0, 100.0, 100.0],
        "high": [101.0, 101.0, 101.0],
        "low": [99.0, 99.0, 99.0],
        "close": [100.0, 100.0, 100.0],
        "session_date": [stamp.date() for stamp in stamps],
        "source_file": ["synthetic"] * 3,
    })
    daily = daily_aggregates(frame)
    assert int(daily.iloc[0]["max_unchanged_close_run"]) == 3


def test_official_close_override_uses_nse_close(tmp_path):
    daily = pd.DataFrame({
        "session_date": pd.to_datetime(["2019-02-14", "2019-02-15"]),
        "session_open": [100.0, 101.0],
        "session_high": [105.0, 106.0],
        "session_low": [99.0, 100.0],
        "session_close": [103.0, 104.0],
        "bars": [375, 375],
    })
    official = pd.DataFrame({
        "session_date": ["2019-02-14", "2019-02-15"],
        "official_close": [103.5, 104.5],
    })
    path = tmp_path / "official.csv"
    official.to_csv(path, index=False)
    result, report = apply_official_daily_closes(daily, path)
    assert result["session_close"].tolist() == [103.5, 104.5]
    assert result["session_close_archive"].tolist() == [103.0, 104.0]
    assert report["official_sessions_matched"] == 2



def test_selective_threshold_is_selected_on_development_and_reported_on_holdout():
    development = []
    # 30 confident correct predictions; 10 lower-confidence incorrect predictions.
    for _ in range(30):
        development.append({"y_true": 1, "p_up": 0.80})
    for _ in range(10):
        development.append({"y_true": 0, "p_up": 0.52})
    holdout = [
        {"y_true": 1, "p_up": 0.82},
        {"y_true": 1, "p_up": 0.78},
        {"y_true": 1, "p_up": 0.77},
        {"y_true": 1, "p_up": 0.76},
        {"y_true": 0, "p_up": 0.20},
        {"y_true": 0, "p_up": 0.25},
        {"y_true": 1, "p_up": 0.30},
        {"y_true": 1, "p_up": 0.48},
        {"y_true": 0, "p_up": 0.60},
        {"y_true": 1, "p_up": 0.53},
    ]

    report = evaluate_selective_threshold(development, holdout, target_accuracy=0.70, minimum_predictions=20)

    assert report["threshold_selected_on_development"] == 0.55
    assert report["development_accuracy"] == 1.0
    assert report["development_predictions"] == 30
    assert report["holdout_predictions"] == 7
    assert abs(report["holdout_accuracy"] - (6 / 7)) < 1e-12


def test_selective_threshold_does_not_claim_70_without_development_evidence():
    development = [{"y_true": i % 2, "p_up": 0.60 if i % 2 == 0 else 0.40} for i in range(40)]
    holdout = [{"y_true": i % 2, "p_up": 0.60 if i % 2 == 0 else 0.40} for i in range(20)]

    report = evaluate_selective_threshold(development, holdout, target_accuracy=0.70, minimum_predictions=20)

    assert report["threshold_selected_on_development"] is None
    assert report["holdout_accuracy"] is None
    assert report["status"] == "NO_DEVELOPMENT_THRESHOLD_MET"



def test_technical_indicators_are_calculated_from_prior_completed_sessions_only():
    dates = pd.bdate_range("2024-01-01", periods=90)
    close = pd.Series([100.0 + i * 0.7 + (i % 5) * 0.2 for i in range(90)])
    daily = pd.DataFrame({
        "session_date": dates,
        "session_open": close - 0.3,
        "session_high": close + 1.0,
        "session_low": close - 1.0,
        "session_close": close,
    })
    anchor_date = pd.Timestamp("2024-05-06")
    anchor_row = pd.Series({
        "anchor_price": 165.0,
        "anchor_timestamp": pd.Timestamp("2024-05-06 10:00:00", tz="Asia/Kolkata"),
    })
    values = _calculate_features(
        daily=daily,
        minutes=pd.DataFrame(columns=["timestamp", "open", "high", "low", "close", "session_date"]),
        anchor_date=anchor_date,
        anchor_row=anchor_row,
        previous_cycle_return=0.01,
        previous_cycle_label="UP",
        previous_expiry=pd.Timestamp("2024-05-02"),
    )
    technical = [
        "rsi_14", "macd", "macd_signal", "macd_hist", "sma_5_gap",
        "sma_20_gap", "ema_12_26_gap", "bb_percent_b", "bb_width",
        "atr_14_pct", "adx_14", "stoch_k_14", "momentum_10", "cci_20",
    ]
    assert set(technical).issubset(values)
    assert all(pd.notna(values[name]) for name in technical)
    assert set(technical).issubset(FEATURE_COLUMNS)


def test_minute_loader_preserves_valid_volume_and_marks_invalid_as_missing(tmp_path):
    path = tmp_path / "with_volume.csv"
    path.write_text(
        "Timestamp,Open,High,Low,Close,Volume\\n"
        "2025-01-06 09:15:00,100,101,99,100.5,1000\\n"
        "2025-01-06 09:16:00,100.5,102,100,101.5,-5\\n",
        encoding="utf-8",
    )
    data, _ = load_minute_files([path])
    assert data["volume"].iloc[0] == 1000
    assert pd.isna(data["volume"].iloc[1])


def test_daily_aggregates_reports_volume_only_for_complete_sessions():
    stamps = pd.date_range("2025-01-06 09:15:00", periods=3, freq="min", tz="Asia/Kolkata")
    frame = pd.DataFrame({
        "timestamp": stamps,
        "open": [100.0, 100.0, 100.0],
        "high": [101.0, 101.0, 101.0],
        "low": [99.0, 99.0, 99.0],
        "close": [100.0, 100.0, 100.0],
        "volume": [10.0, 20.0, 30.0],
        "session_date": [stamp.date() for stamp in stamps],
    })
    daily = daily_aggregates(frame)
    assert daily.loc[0, "session_volume"] == 60.0
    assert daily.loc[0, "volume_coverage"] == 1.0
    frame.loc[1, "volume"] = float("nan")
    partial = daily_aggregates(frame)
    assert pd.isna(partial.loc[0, "session_volume"])
    assert partial.loc[0, "volume_coverage"] == 2 / 3


def test_candle_volume_features_use_only_completed_sessions_before_anchor():
    dates = pd.bdate_range("2024-01-01", periods=100)
    close = pd.Series([100.0 + i * 0.4 + (i % 4) * 0.1 for i in range(100)])
    daily = pd.DataFrame({
        "session_date": dates,
        "session_open": close - 0.2,
        "session_high": close + 1.0,
        "session_low": close - 1.0,
        "session_close": close,
        "session_volume": [1000.0 + i * 25 for i in range(100)],
    })
    anchor_date = pd.Timestamp("2024-05-20")
    anchor_row = pd.Series({
        "anchor_price": 150.0,
        "anchor_timestamp": pd.Timestamp("2024-05-20 10:00:00", tz="Asia/Kolkata"),
    })
    empty_minutes = pd.DataFrame(columns=["timestamp", "open", "high", "low", "close", "session_date"])
    values = _calculate_features(
        daily, empty_minutes, anchor_date, anchor_row, 0.01, "UP", pd.Timestamp("2024-05-16")
    )
    latest = daily.loc[daily["session_date"] < anchor_date].iloc[-1]
    expected_body = (latest["session_close"] - latest["session_open"]) / latest["session_open"]
    assert abs(values["candle_body_pct"] - expected_body) < 1e-12
    assert 0.0 <= values["candle_close_location"] <= 1.0
    assert values["volume_rel20"] > 0
    assert pd.notna(values["volume_z20"])
    assert set([
        "candle_body_pct", "candle_upper_wick_pct", "candle_lower_wick_pct",
        "candle_close_location", "candle_range_pct", "volume_rel20", "volume_z20",
        "price_volume_efficiency",
    ]).issubset(FEATURE_COLUMNS)
    # Appending future observations must not change the historical feature vector.
    future = daily.copy()
    future.loc[len(future)] = [pd.Timestamp("2024-06-01"), 999, 1000, 998, 999, 1e9]
    future_values = _calculate_features(
        future, empty_minutes, anchor_date, anchor_row, 0.01, "UP", pd.Timestamp("2024-05-16")
    )
    for key in ("candle_body_pct", "candle_close_location", "volume_rel20", "volume_z20"):
        assert values[key] == future_values[key]
