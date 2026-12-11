import pytest
from datetime import date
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