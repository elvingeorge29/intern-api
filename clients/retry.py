import time
import logging
import requests

logger = logging.getLogger(__name__)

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
                    logger.warning(f"Server error {response.status_code}. Retrying in {wait_time}s...")
                    time.sleep(wait_time)
                    continue
                else:
                    response.raise_for_status()
            
            if response.status_code == 429:     #Retry on 429 (Too Many Requests)
                if attempt < max_attempts - 1:
                    retry_after = response.headers.get("Retry-After")
                    wait_time = int(retry_after) if retry_after else delays[attempt]
                    logger.warning(f"Rate limited. Retrying in {wait_time}s...")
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
                logger.warning(f"Network error. Retrying in {wait_time}s...")
                time.sleep(wait_time)
            else:
                logger.error(f"Failed after {max_attempts} attempts.")
                raise
    
    raise last_exception