import pandas as pd

from scripts.audit_trademarkk_anchor import compare_anchor


def test_compare_anchor_matches_same_open_and_timestamp():
    primary = pd.DataFrame({
        "timestamp": pd.to_datetime(["2024-01-02 10:00:00+05:30"]),
        "open": [21000.0],
    })
    independent = pd.DataFrame({
        "timestamp": pd.to_datetime(["2024-01-02 10:00:00+05:30"]),
        "open": [21000.0],
    })
    rows, report = compare_anchor(primary, independent)
    assert len(rows) == 1
    assert report["status"] == "DIAGNOSTIC_ONLY"
    assert report["matched_sessions"] == 1
    assert report["timestamp_exact_matches"] == 1
    assert report["anchor_mismatches_over_1_point"] == 0
    assert report["official_source_gate"] == "NOT_PASSED"


def test_compare_anchor_marks_no_overlap():
    primary = pd.DataFrame({
        "timestamp": pd.to_datetime(["2024-01-02 10:00:00+05:30"]),
        "open": [21000.0],
    })
    independent = pd.DataFrame({
        "timestamp": pd.to_datetime(["2024-01-03 10:00:00+05:30"]),
        "open": [21010.0],
    })
    rows, report = compare_anchor(primary, independent)
    assert rows.empty
    assert report["status"] == "NO_OVERLAP"
    assert report["matched_sessions"] == 0
