import requests
import logging
from config import FRED_API_KEY
from clients.retry import get_with_retry

logger = logging.getLogger(__name__)

def fetch_observations(series_id, start):
    url = "https://api.stlouisfed.org/fred/series/observations"
    params = {
        "series_id": series_id,
        "api_key": FRED_API_KEY,
        "file_type": "json",
        "observation_start": start
    }
    try:
        response = get_with_retry(url, params=params, timeout=10)
        response.raise_for_status()
        return response.json()["observations"]
    except requests.exceptions.HTTPError as e:
        logger.warning(f"HTTP Error for {series_id}: {e.response.text}")
        return None
    except requests.exceptions.RequestException:
        logger.warning(f"Network Error occurred for {series_id}.")
        return None