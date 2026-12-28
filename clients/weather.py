import logging
import requests
from clients.retry import get_with_retry

logger = logging.getLogger(__name__)

def fetch_daily_weather(latitude, longitude):
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum",
        "past_days": 7,
        "forecast_days": 0,
        "timezone": "auto"
    }
    try:
        response = get_with_retry(url, params=params, timeout=10)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.HTTPError as e:
        logger.warning(f"HTTP Error: {e}")
        return None
    except requests.exceptions.RequestException as e:
        logger.warning(f"Network Error: {e}")
        return None