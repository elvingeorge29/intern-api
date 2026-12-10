import pytest 
import requests
from tests.conftest import MockResponse
from clients.weather import fetch_daily_weather

SAMPLE_DATA = {     #Fake sample data
    "daily": {
        "time": ["2026-11-04", "2026-11-05"],
        "temperature_2m_max": [10.1, 10.7],
        "temperature_2m_min": [5.9, 4.0],
        "precipitation_sum": [0.0, 0.0]
    }
}

TEST_LOCATIONS = [      #Fake locations
    {"name": "Test City", "lat": 40.0, "lon": -90.0},
    {"name": "Fail City", "lat": 999, "lon": -90.0}
]

def test_fetch_daily_weather_success(monkeypatch):  #Ensures that a successful request works
    def mock_get(*args, **kwargs):
        return MockResponse(SAMPLE_DATA, 200)
    monkeypatch.setattr(requests, "get", mock_get)
    
    data = fetch_daily_weather(40.0, -90.0)
    assert data == SAMPLE_DATA

def test_fetch_daily_weather_400_error(monkeypatch, capsys):    #Ensures that a 400 error is caught
    def mock_get(*args, **kwargs):
        return MockResponse({"error": "Bad Request"}, 400)
    monkeypatch.setattr(requests, "get", mock_get)
    data = fetch_daily_weather(999, -90.0)  #Runs real function with fake lat 
    assert data is None
    captured = capsys.readouterr()      #Capsys tool used, grabs all that was printed to terminal and stores it in captured 
    assert "HTTP Error" in captured.out
    assert "400 Error" in captured.out


def test_fetch_daily_weather_sends_correct_params(monkeypatch):
    captured_params = {}
    def mock_get(url, params, timeout):
        captured_params.update(params)
        return MockResponse(SAMPLE_DATA, 200, url)
    monkeypatch.setattr(requests, "get", mock_get)
    fetch_daily_weather(40.0, -90.0)
    assert captured_params["timezone"] == "auto"
    assert captured_params["forecast_days"] == 0

@pytest.mark.parametrize("error_class", [
    requests.exceptions.ConnectionError,
    requests.exceptions.Timeout
])
def test_fetch_daily_weather_network_errors(monkeypatch, error_class):
    def mock_get(*args, **kwargs):
        raise error_class("Network error")
    monkeypatch.setattr(requests, "get", mock_get)
    data = fetch_daily_weather(40.0, -90.0)
    assert data is None

