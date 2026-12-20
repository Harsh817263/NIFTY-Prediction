from __future__ import annotations

import pandas as pd

from scripts.research_core import attach_lagged_context


def test_context_features_use_previous_observed_session_only(tmp_path):
    context = pd.DataFrame({
        "date": ["2025-01-02", "2025-01-03", "2025-01-06", "2025-01-02", "2025-01-03", "2025-01-06"],
        "symbol": ["india_vix"] * 3 + ["sp500"] * 3,
        "close": [15.0, 16.0, 14.0, 5900.0, 6000.0, 6100.0],
    })
    path = tmp_path / "daily_context.csv"
    context.to_csv(path, index=False)
    daily = pd.DataFrame({"session_date": pd.to_datetime(["2025-01-02", "2025-01-03", "2025-01-06"])})
    result, report = attach_lagged_context(daily, path)

    assert report["available"] is True
    assert pd.isna(result.loc[0, "ctx_india_vix"])
    assert result.loc[1, "ctx_india_vix"] == 15.0
    assert result.loc[2, "ctx_india_vix"] == 16.0
    assert pd.isna(result.loc[1, "ctx_india_vix_ret1"])
    assert abs(result.loc[2, "ctx_india_vix_ret1"] - (16.0 / 15.0 - 1.0)) < 1e-12
    assert abs(result.loc[2, "ctx_sp500_ret1"] - (6000.0 / 5900.0 - 1.0)) < 1e-12


def test_context_missing_is_nonfatal_and_leaves_daily_unchanged(tmp_path):
    daily = pd.DataFrame({"session_date": pd.to_datetime(["2025-01-02"])})
    result, report = attach_lagged_context(daily, tmp_path / "missing.csv")
    assert report["available"] is False
    assert result.equals(daily)
