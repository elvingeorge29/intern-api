import pytest
import requests
from clients.retry import get_with_retry
from tests.conftest import MockResponse

def test_success_no_retry(monkeypatch, no_real_sleep):
    """Test: A successful request returns immediately with no delays."""
    def mock_get(*args, **kwargs):
        return MockResponse({"data": "ok"}, 200)
    monkeypatch.setattr(requests, "get", mock_get)
    
    response = get_with_retry("https://example.com", {})
    assert response.status_code == 200
    assert len(no_real_sleep) == 0  #No sleep

def test_retry_on_timeout_then_success(monkeypatch, no_real_sleep):
    """Test: A timeout is retried, then succeeds on the second attempt."""
    call_count = 0
    def mock_get(*args, **kwargs):
        nonlocal call_count
        call_count += 1
        if call_count == 1:
            raise requests.exceptions.Timeout("Timeout connecting to https://api.stlouisfed.org?api_key=SECRET_KEY")
        return MockResponse({"data": "ok"}, 200)
    monkeypatch.setattr(requests, "get", mock_get)
    
    response = get_with_retry("https://example.com", {})
    assert response.status_code == 200
    assert len(no_real_sleep) == 1
    assert no_real_sleep[0] == 2  #Waited 2s

def test_gives_up_after_3_attempts(monkeypatch, no_real_sleep):
    """Test: Gives up after 3 failed attempts with the right delays."""
    def mock_get(*args, **kwargs):
        raise requests.exceptions.ConnectionError("Failed to connect to https://api.stlouisfed.org?api_key=SECRET_KEY")
    monkeypatch.setattr(requests, "get", mock_get)
    
    with pytest.raises(requests.exceptions.ConnectionError):
        get_with_retry("https://example.com", {})
    assert len(no_real_sleep) == 2
    assert no_real_sleep == [2, 4]  #2s, then 4s

def test_no_retry_on_400(monkeypatch, no_real_sleep):
    """Test: A 400 error is NOT retried."""
    def mock_get(*args, **kwargs):
        return MockResponse({"error": "Bad Request"}, 400)
    monkeypatch.setattr(requests, "get", mock_get)
    
    with pytest.raises(requests.exceptions.HTTPError):
        get_with_retry("https://example.com", {})
    assert len(no_real_sleep) == 0  #No retries

def test_retry_on_500(monkeypatch, no_real_sleep):
    """Test: A 500 error is retried, then succeeds."""
    call_count = 0
    def mock_get(*args, **kwargs):
        nonlocal call_count
        call_count += 1
        if call_count == 1:
            return MockResponse({"error": "Server Error"}, 500)
        return MockResponse({"data": "ok"}, 200)
    monkeypatch.setattr(requests, "get", mock_get)
    
    response = get_with_retry("https://example.com", {})
    assert response.status_code == 200
    assert len(no_real_sleep) == 1
    assert no_real_sleep[0] == 2

def test_follows_retry_after(monkeypatch, no_real_sleep):
    """Test: A 429 with Retry-After header waits for the specified time."""
    call_count = 0
    def mock_get(*args, **kwargs):
        nonlocal call_count
        call_count += 1
        if call_count == 1:
            response = MockResponse({"error": "Too Many Requests"}, 429)
            response.headers = {"Retry-After": "5"}
            return response
        return MockResponse({"data": "ok"}, 200)
    monkeypatch.setattr(requests, "get", mock_get)
    
    response = get_with_retry("https://example.com", {})
    assert response.status_code == 200
    assert len(no_real_sleep) == 1
    assert no_real_sleep[0] == 5  #Waited 5s (from header)
    
def test_no_key_in_retry_log(monkeypatch, caplog):
    """Test: The API key should never appear in retry logs."""
    def mock_get(*args, **kwargs):
        raise requests.exceptions.ConnectionError("Failed to connect to https://api.stlouisfed.org?api_key=SECRET_KEY")
    monkeypatch.setattr(requests, "get", mock_get)
    
    with pytest.raises(requests.exceptions.ConnectionError):
        get_with_retry("https://example.com", {})
    
    assert "SECRET_KEY" not in caplog.text

def test_no_retry_on_401(monkeypatch, no_real_sleep):
    """Test: A 401 error is NOT retried."""
    def mock_get(*args, **kwargs):
        return MockResponse({"error": "Unauthorized"}, 401)
    monkeypatch.setattr(requests, "get", mock_get)
    
    with pytest.raises(requests.exceptions.HTTPError):
        get_with_retry("https://example.com", {})
    assert len(no_real_sleep) == 0

def test_no_retry_on_404(monkeypatch, no_real_sleep):
    """Test: A 404 error is NOT retried."""
    def mock_get(*args, **kwargs):
        return MockResponse({"error": "Not Found"}, 404)
    monkeypatch.setattr(requests, "get", mock_get)
    
    with pytest.raises(requests.exceptions.HTTPError):
        get_with_retry("https://example.com", {})
    assert len(no_real_sleep) == 0

def test_retry_on_503_then_success(monkeypatch, no_real_sleep):
    """Test: A 503 error is retried, then succeeds."""
    call_count = 0
    def mock_get(*args, **kwargs):
        nonlocal call_count
        call_count += 1
        if call_count == 1:
            return MockResponse({"error": "Service Unavailable"}, 503)
        return MockResponse({"data": "ok"}, 200)
    monkeypatch.setattr(requests, "get", mock_get)
    
    response = get_with_retry("https://example.com", {})
    assert response.status_code == 200
    assert len(no_real_sleep) == 1

def test_retry_on_429_then_success(monkeypatch, no_real_sleep):
    """Test: A 429 error is retried, then succeeds."""
    call_count = 0
    def mock_get(*args, **kwargs):
        nonlocal call_count
        call_count += 1
        if call_count == 1:
            return MockResponse({"error": "Too Many Requests"}, 429, headers={"Retry-After": "5"})
        return MockResponse({"data": "ok"}, 200)
    monkeypatch.setattr(requests, "get", mock_get)
    
    response = get_with_retry("https://example.com", {})
    assert response.status_code == 200
    assert len(no_real_sleep) == 1
    assert no_real_sleep[0] == 5

def test_5xx_never_recovers_raises(monkeypatch, no_real_sleep):
    """Test: A 5xx that never recovers raises an error."""
    def mock_get(*args, **kwargs):
        return MockResponse({"error": "Server Error"}, 500)
    monkeypatch.setattr(requests, "get", mock_get)
    
    with pytest.raises(requests.exceptions.HTTPError):
        get_with_retry("https://example.com", {})
    assert len(no_real_sleep) == 2