import pytest
import requests
from tests.conftest import MockResponse
from datetime import date
from clients.fred import to_price, fetch_observations, fetch_all, main

SAMPLE_FRED_RESPONSE = {        #Sample data from FRED
    "observations": [
        {"date": "2026-11-16", "value": "89.53"},
        {"date": "2026-11-17", "value": "."},  #Missing value
        {"date": "2026-11-18", "value": "90.10"}
    ]
}

def test_to_price_converts_value():
    obs = {"date": "2026-11-16", "value": "89.53"}
    result = to_price("DCOILWTICO", obs)

    assert result["value"] == 89.53
    assert result["date"] == date(2026, 11, 16 )

def test_to_price_handles_missing_value():
    obs = {"date": "2026-11-17", "value": "."}
    result = to_price("DCOILWTICO", obs)
    assert result["value"] is None

def test_fetch_observations_sends_correct_params(monkeypatch):
    captured_params = {}
    
    def mock_get(url, params, timeout):
        captured_params.update(params)
        return MockResponse(SAMPLE_FRED_RESPONSE, 200, url)
    
    monkeypatch.setattr(requests, "get", mock_get)
    fetch_observations("DCOILWTICO", "2026-01-01", "test_key")

    assert captured_params["series_id"] == "DCOILWTICO"
    assert captured_params["file_type"] == "json"
    assert "observation_start" in captured_params

def test_fetch_observations_400_returns_none(monkeypatch, capsys):
    def mock_get(*args, **kwargs):
        return MockResponse({"error": "Bad Request"}, 400)
    monkeypatch.setattr(requests, "get", mock_get)
    
    result = fetch_observations("DCOILWTICO", "2026-01-01", "test_key")
    assert result is None
    
    captured = capsys.readouterr()
    assert "HTTP Error" in captured.out

def test_key_never_printed_on_http_error(monkeypatch, capsys):
    def mock_get(*args, **kwargs):
        return MockResponse({"error": "Bad Request"}, 400, url="https://api.stlouisfed.org?api_key=SECRET_KEY")
    monkeypatch.setattr(requests, "get", mock_get)
    
    fetch_observations("DCOILWTICO", "2026-01-01", "test_key")    
    captured = capsys.readouterr()
    assert "SECRET_KEY" not in captured.out

def test_key_never_printed_on_connection_error(monkeypatch, capsys):
    def mock_get(*args, **kwargs):
        raise requests.exceptions.ConnectionError("Failed to connect to https://api.stlouisfed.org?api_key=SECRET_KEY")
    monkeypatch.setattr(requests, "get", mock_get)
    
    fetch_observations("DCOILWTICO", "2026-01-01", "test_key")
    captured = capsys.readouterr()
    
    assert "SECRET_KEY" not in captured.out

def test_main_no_key_returns_1(monkeypatch, capsys):
    import clients.fred as fred_module
    monkeypatch.setattr(fred_module, "FRED_API_KEY", None)
    with pytest.raises(SystemExit) as e:
        fred_module.main()
    assert e.value.code == 1
    captured = capsys.readouterr()
    assert "FRED_API_KEY is missing" in captured.out

def test_main_returns_0_on_success(monkeypatch):
    def mock_get(*args, **kwargs):
        return MockResponse(SAMPLE_FRED_RESPONSE, 200)
    monkeypatch.setattr(requests, "get", mock_get)
    monkeypatch.setattr("clients.fred.save", lambda x: 1)
    with pytest.raises(SystemExit) as e:
        main()
    assert e.value.code == 0

def test_fetch_observations_sends_correct_params(monkeypatch):
    captured_params = {}
    def mock_get(url, params, timeout):
        captured_params.update(params)
        return MockResponse(SAMPLE_FRED_RESPONSE, 200, url)
    monkeypatch.setattr(requests, "get", mock_get)
    fetch_observations("DCOILWTICO", "2026-01-01", "test_key")
    assert captured_params["observation_start"] == "2026-01-01"
    assert captured_params["api_key"] == "test_key"

