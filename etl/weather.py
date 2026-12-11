import sys
import logging
logger = logging.getLogger(__name__)
from datetime import date
from clients.weather import fetch_daily_weather
from database import SessionLocal
from storage import save_weather

LOCATIONS = [
    {"name": "Des Moines", "lat": 41.5868, "lon": -93.6250},
    {"name": "Midland", "lat": 31.9974, "lon": -102.0779},
    {"name": "Wichita", "lat": 37.6872, "lon": -97.3301}
]

def extract():
    results = []
    failed = []
    for loc in LOCATIONS:
        data = fetch_daily_weather(loc["lat"], loc["lon"])
        if data is None:
            failed.append(loc["name"])
        else:
            results.append({"location": loc["name"], "data": data})
    return results, failed

def transform(raw_data):
    transformed = []
    rejected = 0
    for item in raw_data:
        location = item["location"]
        data = item["data"]
        
        try:
            dates = data["daily"]["time"]
            highs = data["daily"]["temperature_2m_max"]
            lows = data["daily"]["temperature_2m_min"]
            precips = data["daily"]["precipitation_sum"]
        except (KeyError, TypeError):
            rejected += 1
            continue
        
        try:
            for date_str, high, low, precip in zip(dates, highs, lows, precips, strict=True):
                if high is None or low is None:
                    rejected += 1
                    continue
                if high < -90 or high > 57 or low < -90 or low > 57:
                    rejected += 1
                    continue
                if high < low:
                    rejected += 1
                    continue
                if precip is not None and precip < 0:
                    rejected += 1
                    continue
                row = {
                    "location": location,
                    "date": date.fromisoformat(date_str),
                    "high_c": high,
                    "low_c": low,
                    "precip_mm": precip
                }
                transformed.append(row)
        except (ValueError, TypeError):
            rejected += len(dates)
            transformed = [r for r in transformed if r["location"] != location]
    return transformed, rejected

def load(rows):
    db = SessionLocal()
    try:
        count = save_weather(db, rows)
        return count
    finally:
        db.close()

def run():
    logger.info("Extracting weather data...")
    raw_data, failed = extract()
    
    logger.info(f"Transforming {len(raw_data)} locations...")
    rows, rejected = transform(raw_data)
    logger.info(f"Transformed {len(rows)} rows, rejected {rejected}.")
    
    try:
        saved = load(rows)
        logger.info(f"Saved {saved} rows to the database.")
    except Exception as e:
        logger.error(f"ERROR: Failed to save data: {e}")
        sys.exit(1)
    
    if failed:
        logger.warning(f"Failed to fetch data for: {', '.join(failed)}")
        return 1
    return 0

if __name__ == "__main__":
    import sys 
    from logging_config import setup_logging
    
    logger = setup_logging("weather")
    try:
        exit_code = run()
        logger.info(f"Run finished with exit code {exit_code}.")
        sys.exit(exit_code)
    except Exception:
        logger.exception("Unexpected crash")
        sys.exit(1)