import time
import logging
import requests
from urllib.parse import urlparse

logger = logging.getLogger(__name__)

def describe(url):
    """Return a safe description of the URL (path only, no query string)."""
    parsed = urlparse(url)
    return f"{parsed.netloc}{parsed.path}"

def get_with_retry(url, params, timeout=10, max_attempts=3):
    """
    Make a GET request with retries and exponential backoff.
    Retries on connection errors, timeouts, and 5xx errors.
    Follows Retry-After header if present.
    """
    delays = [2, 4]  #Wait 2s, then 4s
    last_exception = None
    
    for attempt in range(max_attempts):
        try:
            response = requests.get(url, params=params, timeout=timeout)
            
            if response.status_code >= 500:     #Retry on 5xx errors
                if attempt < max_attempts - 1:
                    wait_time = delays[attempt] if attempt < len(delays) else delays[-1]
                    logger.warning(f"Request to {describe(url)} failed with {response.status_code} (attempt {attempt + 1}/{max_attempts}). Retrying in {wait_time}s...")
                    time.sleep(wait_time)
                    continue
                else:
                    response.raise_for_status()
            
            if response.status_code == 429:     #Retry on 429 (Too Many Requests)
                if attempt < max_attempts - 1:
                    retry_after = response.headers.get("Retry-After")
                    wait_time = int(retry_after) if retry_after else delays[attempt]
                    logger.warning(f"Request to {describe(url)} rate limited (attempt {attempt + 1}/{max_attempts}). Retrying in {wait_time}s...")
                    time.sleep(wait_time)
                    continue
                else:
                    response.raise_for_status()
            
            response.raise_for_status()     #Success or non-retryable error
            return response
            
        except (requests.exceptions.ConnectionError, requests.exceptions.Timeout) as e:
            last_exception = e
            if attempt < max_attempts - 1:
                wait_time = delays[attempt] if attempt < len(delays) else delays[-1]
                logger.warning(f"Request to {describe(url)} failed (attempt {attempt + 1}/{max_attempts}). Retrying in {wait_time}s...")
                time.sleep(wait_time)
            else:
                logger.error(f"Failed after {max_attempts} attempts.")
                raise
    
    raise last_exception