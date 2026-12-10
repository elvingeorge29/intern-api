import sys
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
            date_str = obs["date"]
            value_str = obs["value"]
            
            if value_str == ".":
                value = None
            else:
                try:
                    value = float(value_str)
                except ValueError:
                    rejected += 1
                    continue
            
            try:
                row = {
                    "series_id": series["id"],
                    "date": datetime.strptime(date_str, "%Y-%m-%d").date(),
                    "value": value
                }
                transformed.append(row)
            except ValueError:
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
    print("Extracting FRED data...")
    raw_data, failed = extract()
    
    print(f"Transforming {len(raw_data)} series...")
    rows, rejected = transform(raw_data)
    print(f"Transformed {len(rows)} rows, rejected {rejected}.")
    
    try:
        saved = load(rows)
        print(f"Saved {saved} rows to the database.")
    except Exception as e:
        print(f"ERROR: Failed to save data: {e}")
        sys.exit(1)
    
    if failed:
        print(f"Failed to fetch data for: {', '.join(failed)}")
        sys.exit(1)
    sys.exit(0)

if __name__ == "__main__":
    run()