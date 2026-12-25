import logging
import pytest
from logging_config import setup_logging


@pytest.fixture
def tmp_logging(monkeypatch, tmp_path):
    """Redirect the logs folder to tmp_path and reset root logger handlers."""
    monkeypatch.setattr("logging_config.__file__", str(tmp_path / "logging_config.py"))
    
    root = logging.getLogger()
    for handler in root.handlers[:]:
        root.removeHandler(handler)
        handler.close()
    
    yield tmp_path
    
    for handler in root.handlers[:]:
        root.removeHandler(handler)
        handler.close()


def test_info_reaches_file(tmp_logging):
    """Test: INFO messages are written to the log file."""
    logger = setup_logging("test_info")
    logger.info("hello info")
    
    # Flush all handlers so the message is written to disk
    for handler in logging.getLogger().handlers:
        handler.flush()
    
    log_file = tmp_logging / "logs" / "test_info.log"
    assert log_file.exists()
    assert "hello info" in log_file.read_text()


def test_debug_message_with_key_does_not_reach_file(tmp_logging):
    """Test: A DEBUG message from urllib3 containing a key is not logged."""
    logger = setup_logging("test_debug")
    
    urllib3_logger = logging.getLogger("urllib3")
    urllib3_logger.debug("Connecting to https://api.example.com?api_key=SECRET_KEY")
    
    for handler in logging.getLogger().handlers:
        handler.flush()
    
    log_file = tmp_logging / "logs" / "test_debug.log"
    content = log_file.read_text() if log_file.exists() else ""
    assert "SECRET_KEY" not in content


def test_second_setup_appends(tmp_logging):
    """Test: A second setup_logging call appends to the existing log file."""
    logger1 = setup_logging("test_append")
    logger1.info("first run")
    
    # Flush before closing handlers
    for handler in logging.getLogger().handlers:
        handler.flush()
    
    # Clear handlers so setup_logging creates new ones
    root = logging.getLogger()
    for handler in root.handlers[:]:
        root.removeHandler(handler)
        handler.close()
    
    logger2 = setup_logging("test_append")
    logger2.info("second run")
    
    for handler in logging.getLogger().handlers:
        handler.flush()
    
    log_file = tmp_logging / "logs" / "test_append.log"
    content = log_file.read_text()
    assert "first run" in content
    assert "second run" in content