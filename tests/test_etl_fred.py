import pytest
import requests
from datetime import date
from tests.conftest import MockResponse
from etl.fred import transform, run
import logging

def test_missing_api_key_returns_1(monkeypatch, caplog):
    caplog.set_level(logging.INFO)
    import etl.fred as fred_module
    monkeypatch.setattr(fred_module, "FRED_API_KEY", None)
    
    exit_code = run()
    assert exit_code == 1
    assert "FRED_API_KEY is missing" in caplog.text

SAMPLE_FRED_RESPONSE = [
    {"date": "2026-11-16", "value": "89.53"},
    {"date": "2026-11-17", "value": "."},
    {"date": "2026-11-18", "value": "90.10"}
]

def test_transform_converts_value():
    raw = [{"series": {"id": "DCOILWTICO"}, "data": SAMPLE_FRED_RESPONSE}]
    rows, rejected = transform(raw)
    assert len(rows) == 3
    assert rejected == 0
    assert rows[0]["series_id"] == "DCOILWTICO"
    assert rows[0]["date"] == date(2026, 11, 16)
    assert rows[0]["value"] == 89.53
    assert rows[1]["value"] is None
    assert rows[2]["value"] == 90.10

def test_transform_rejects_bad_value():
    bad_data = [{"date": "2026-11-20", "value": "not-a-number"}]
    raw = [{"series": {"id": "DCOILWTICO"}, "data": bad_data}]
    rows, rejected = transform(raw)
    assert len(rows) == 0
    assert rejected == 1

def test_transform_rejects_bad_date():
    bad_data = [{"date": "not-a-date", "value": "80.00"}]
    raw = [{"series": {"id": "DCOILWTICO"}, "data": bad_data}]
    rows, rejected = transform(raw)
    assert len(rows) == 0
    assert rejected == 1

def test_missing_api_key_returns_1(monkeypatch, caplog):
    import etl.fred as fred_module
    monkeypatch.setattr(fred_module, "FRED_API_KEY", None)
    
    exit_code = run()
    assert exit_code == 1
    assert "FRED_API_KEY is missing" in caplog.text

def test_transform_keeps_negative_price():
    """Test: A negative price is kept (e.g., WTI went negative in 2020)."""
    data = [{"date": "2020-04-20", "value": "-36.98"}]
    raw = [{"series": {"id": "DCOILWTICO"}, "data": data}]
    rows, rejected = transform(raw)
    assert len(rows) == 1
    assert rejected == 0
    assert rows[0]["value"] == -36.98

def test_run_returns_1_when_series_fails(monkeypatch):
    """Test: run() returns 1 when a series fails."""
    def mock_get(*args, **kwargs):
        return MockResponse({"error": "Bad Request"}, 400)
    monkeypatch.setattr(requests, "get", mock_get)
    monkeypatch.setattr("etl.fred.load", lambda rows: len(rows))
    
    exit_code = run()
    assert exit_code == 1