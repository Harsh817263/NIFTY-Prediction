import pandas as pd

from scripts.compare_sandeep_minute_source import compare


def test_compare_accepts_archive_close_primary_column():
    alternative = pd.DataFrame({
        "session_date": [pd.Timestamp("2024-01-02").date()],
        "alternative_open": [100.0],
        "alternative_high": [105.0],
        "alternative_low": [99.0],
        "alternative_close": [104.0],
    })
    official = pd.DataFrame({
        "session_date": ["2024-01-02"],
        "official_open": [100.0],
        "official_high": [105.0],
        "official_low": [99.0],
        "official_close": [104.0],
    })
    primary = pd.DataFrame({
        "session_date": ["2024-01-02"],
        "session_open": [100.0],
        "session_high": [105.0],
        "session_low": [99.0],
        "archive_close": [104.0],
    })

    rows, yearly, report = compare(alternative, official, primary)

    assert len(rows) == 1
    assert len(yearly) == 1
    assert rows.loc[0, "secondary_vs_primary_close_abs_difference"] == 0.0
    assert report["secondary_vs_primary_close_exact_matches"] == 1
    assert report["data_status"] == "DIAGNOSTIC_ONLY"


def test_compare_returns_clear_status_when_no_official_overlap():
    alternative = pd.DataFrame({
        "session_date": [pd.Timestamp("2024-01-02").date()],
        "alternative_open": [100.0],
        "alternative_high": [105.0],
        "alternative_low": [99.0],
        "alternative_close": [104.0],
    })
    official = pd.DataFrame({
        "session_date": ["2024-02-02"],
        "official_open": [100.0],
        "official_high": [105.0],
        "official_low": [99.0],
        "official_close": [104.0],
    })
    primary = pd.DataFrame({
        "session_date": ["2024-01-02"],
        "archive_close": [104.0],
    })

    rows, yearly, report = compare(alternative, official, primary)

    assert rows.empty
    assert yearly.empty
    assert list(yearly.columns) == ["year"]
    assert report["sessions_compared"] == 0
    assert report["data_status"] == "NO_OVERLAP"
