import pytest
from datetime import date
from etl.weather import transform

SAMPLE_DATA = {
    "daily": {
        "time": ["2026-11-04", "2026-11-05"],
        "temperature_2m_max": [10.1, 10.7],
        "temperature_2m_min": [5.9, 4.0],
        "precipitation_sum": [0.0, 0.0]
    }
}

def test_transform_pairs_arrays():                             # Renamed from test_to_days_pairs_arrays
    raw = [{"location": "Test City", "data": SAMPLE_DATA}]
    rows, rejected = transform(raw)
    assert len(rows) == 2
    assert rows[0]["location"] == "Test City"
    assert rows[0]["date"] == date(2026, 11, 4)
    assert rows[0]["high_c"] == 10.1

def test_transform_rejects_mismatched_arrays():
    bad_data = {
        "daily": {
            "time": ["2026-11-04", "2026-11-05"],
            "temperature_2m_max": [10.1],
            "temperature_2m_min": [5.9, 4.0],
            "precipitation_sum": [0.0, 0.0]
        }
    }
    raw = [{"location": "Test City", "data": bad_data}]
    rows, rejected = transform(raw)
    assert len(rows) == 0
    assert rejected >= 1