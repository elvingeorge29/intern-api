import pytest
import requests
from datetime import date
from tests.conftest import MockResponse
from etl.weather import transform, extract, run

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

def test_one_location_fails_others_succeed(monkeypatch):
    """Test that one failed location doesn't stop the others."""
    test_locations = [
        {"name": "Test City", "lat": 40.0, "lon": -90.0},
        {"name": "Fail City", "lat": 999, "lon": -90.0}
    ]
    monkeypatch.setattr("etl.weather.LOCATIONS", test_locations)
    def mock_get(url, params, timeout):
        if params["latitude"] == 999:
            return MockResponse({"error": "Bad Request"}, 400)
        else:
            return MockResponse(SAMPLE_DATA, 200)
    monkeypatch.setattr(requests, "get", mock_get)
    raw_data, failed = extract()
    assert len(raw_data) == 1  #Test City succeeded
    assert len(failed) == 1    #Fail City failed

def test_run_returns_0_on_success(monkeypatch):
    def mock_get(*args, **kwargs):
        return MockResponse(SAMPLE_DATA, 200)
    monkeypatch.setattr(requests, "get", mock_get)
    monkeypatch.setattr("etl.weather.load", lambda rows: len(rows))
    
    exit_code = run()
    assert exit_code == 0

def test_run_returns_1_on_failure(monkeypatch):
    def mock_get(*args, **kwargs):
        return MockResponse({"error": "Bad Request"}, 400)
    monkeypatch.setattr(requests, "get", mock_get)
    monkeypatch.setattr("etl.weather.load", lambda rows: 0)
    
    exit_code = run()
    assert exit_code == 1