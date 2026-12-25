import sys
import logging
logger = logging.getLogger(__name__)
from datetime import datetime, timedelta
from clients.fred import fetch_observations
from database import SessionLocal
from storage import save_prices
from config import FRED_API_KEY

SERIES = [
    {"id": "DCOILWTICO", "name": "WTI Crude Oil", "unit": "Dollars per Barrel", "freq": "Daily"},
    {"id": "DHHNGSP", "name": "Henry Hub Natural Gas", "unit": "Dollars per MMBtu", "freq": "Daily"},
    {"id": "PMAIZMTUSDM", "name": "Global Corn Price", "unit": "USD per Metric Ton", "freq": "Monthly"},
    {"id": "PWHEAMTUSDM", "name": "Global Wheat Price", "unit": "USD per Metric Ton", "freq": "Monthly"},
    {"id": "PSOYBUSDM", "name": "Global Soybean Price", "unit": "USD per Metric Ton", "freq": "Monthly"}
]

LOOKBACK_DAYS = 365

def extract():
    start_date = (datetime.now() - timedelta(days=LOOKBACK_DAYS)).strftime("%Y-%m-%d")
    results = []
    failed = []
    for series in SERIES:
        data = fetch_observations(series["id"], start_date)
        if data is None:
            failed.append(series["name"])
        else:
            results.append({"series": series, "data": data})
    return results, failed

def transform(raw_data):
    transformed = []
    rejected = 0
    for item in raw_data:
        series = item["series"]
        data = item["data"]
        for obs in data:
            try:
                date_str = obs["date"]
                value_str = obs["value"]
            except (KeyError, TypeError):
                rejected += 1
                continue
            
            if value_str == ".":
                value = None
            else:
                try:
                    value = float(value_str)
                except (ValueError, TypeError):
                    rejected += 1
                    continue
                
                if str(value).lower() == "nan" or value != value:
                    rejected += 1
                    continue
            
            try:
                row = {
                    "series_id": series["id"],
                    "date": datetime.strptime(date_str, "%Y-%m-%d").date(),
                    "value": value
                }
                transformed.append(row)
            except (ValueError, TypeError):
                rejected += 1
    return transformed, rejected

def load(rows):
    db = SessionLocal()
    try:
        count = save_prices(db, rows)
        return count
    finally:
        db.close()

def run():
    if not FRED_API_KEY:
        logger.error("FRED_API_KEY is missing. Add it to .env file")
        return 1
    
    logger.info("Extracting FRED data...")
    raw_data, failed = extract()
    
    logger.info(f"Transforming {len(raw_data)} series...")
    rows, rejected = transform(raw_data)
    logger.info(f"Transformed {len(rows)} rows, rejected {rejected}.")
    
    try:
        saved = load(rows)
        logger.info(f"Saved {saved} rows to the database.")
    except Exception as e:
        logger.error(f"ERROR: Failed to save data: {e}")
        return 1
    
    if saved == 0:
        logger.error("No rows were saved. Treating as a failed run.")
        return 1
    
    if failed:
        logger.error(f"Failed to fetch data for: {', '.join(failed)}")
        return 1
    return 0

if __name__ == "__main__":
    import sys
    from logging_config import setup_logging
    logger = setup_logging("fred")
    try:
        exit_code = run()
        logger.info(f"Run finished with exit code {exit_code}.")
        sys.exit(exit_code)
    except Exception:
        logger.exception("Unexpected crash")
        sys.exit(1)