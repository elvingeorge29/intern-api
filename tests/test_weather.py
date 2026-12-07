import pytest 
import requests
from datetime import date
from tests.conftest import MockResponse
from clients.weather import to_days, fetch_daily_weather, fetch_all, main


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

def test_to_days_pairs_arrays():        #Makes sure to_days function is taking the raw API data to ckean dictionaries list
    days = to_days("Test City", SAMPLE_DATA)
    assert len(days) == 2
    assert days[0]["location"] == "Test City"
    assert days[0]["date"] == date(2026, 11, 4)
    assert days[0]["high_c"] == 10.1

def test_to_days_raises_on_mismatched_arrays(): #Safety check to ensure code doesn't run bad data 
    bad_data = {        #Fake API response 
        "daily": {
            "time": ["2026-11-04", "2026-11-05"],
            "temperature_2m_max": [10.1], #1 temp 
            "temperature_2m_min": [5.9, 4.0], #2 temps 
            "precipitation_sum": [0.0, 0.0]
        }
    }
    with pytest.raises(ValueError):
        to_days("Test City", bad_data)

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
    assert "Mock error text" in captured.out

def test_fetch_all_one_fails(monkeypatch):  #Ensures that one failed location doesn't stop the other location
    def mock_get(url, params, timeout):
        if params["latitude"] == 40.0:
            return MockResponse(SAMPLE_DATA, 200)
        else:
            return MockResponse({"error": "Bad Request"}, 400)
    monkeypatch.setattr(requests, "get", mock_get)
    
    all_days, failed = fetch_all(TEST_LOCATIONS)
    
    #Should get 2 days for Test City, 0 for Fail City
    assert len(all_days) == 2
    assert failed == ["Fail City"]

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

def test_main_returns_1_on_failure(monkeypatch):
    def mock_get(*args, **kwargs):
        return MockResponse({"error": "Bad Request"}, 400)
    monkeypatch.setattr(requests, "get", mock_get)
    monkeypatch.setattr("clients.weather.save", lambda x: 0)
    with pytest.raises(SystemExit) as e:
        main()
    assert e.value.code == 1

def test_main_returns_0_on_success(monkeypatch):
    def mock_get(*args, **kwargs):
        return MockResponse(SAMPLE_DATA, 200)
    monkeypatch.setattr(requests, "get", mock_get)
    monkeypatch.setattr("clients.weather.save", lambda x: 1)
    with pytest.raises(SystemExit) as e:
        main()
    assert e.value.code == 0