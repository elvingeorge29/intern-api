import requests
from config import FRED_API_KEY
from datetime import datetime, timedelta
from datetime import date
import database
from storage import save_prices

SERIES = [          #Equivalent to locations in weather API
    {"id": "DCOILWTICO", "name": "WTI Crude Oil", "unit": "Dollars per Barrel", "freq": "Daily"},
    {"id": "DHHNGSP", "name": "Henry Hub Natural Gas", "unit": "Dollars per MMBtu", "freq": "Daily"},
    {"id": "PMAIZMTUSDM", "name": "Global Corn Price", "unit": "USD per Metric Ton", "freq": "Monthly"},
    {"id": "PWHEAMTUSDM", "name": "Global Wheat Price", "unit": "USD per Metric Ton", "freq": "Monthly"},
    {"id": "PSOYBUSDM", "name": "Global Soybean Price", "unit": "USD per Metric Ton", "freq": "Monthly"}
]

LOOKBACK_DAYS = 365     #One year history instead of decades of history

def to_price(series_id, observation):   #Function to convert FRED strings to a clean dictionary
    date_str = observation["date"]
    value_str = observation["value"]
    date_obj = date.fromisoformat(date_str)     #Converted the date string to a date Object for Postgres 
    if value_str == ".":    #"." is used for missing values
        return {"series_id": series_id, "date": date_obj, "value": None}        #None means there's no data found
    return {"series_id": series_id, "date": date_obj, "value": float(value_str)}

def fetch_observations(series_id, start):   #Makes the HTTP request to FRED
    url = "https://api.stlouisfed.org/fred/series/observations"
    start_date = (datetime.now() - timedelta(days=LOOKBACK_DAYS)).strftime("%Y-%m-%d")          #Calculate the start date, subtract 365 days, formats it to YY-MM-DD

    params = {      #Parameters we pass
        "series_id": series_id,
        "api_key": FRED_API_KEY,
        "file_type": "json",
        "observation_start": start
    }
    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        return response.json()["observations"]
        
    except requests.exceptions.HTTPError as e:              
        print(f"HTTP Error for {series_id}: {e.response.text}")     #Print FRED's error message, but not the URL 
        return None
        
    except requests.exceptions.RequestException:            
        print(f"Network Error occurred for {series_id}.")   #Print a generic message, but NOT the exception (which might have the key)
        return None

from datetime import datetime, timedelta 

def fetch_all():
    start_date = (datetime.now() - timedelta(days=LOOKBACK_DAYS)).strftime("%Y-%m-%d")
    results = []
    all_prices = []                     #List to hold te daily prices
    for series in SERIES:
        observations = fetch_observations(series["id"], start_date)
        if observations is None:
            results.append({
                "name": series["name"],
                "latest": None,
                "total": 0,
                "missing": 0
            })
            continue
        converted = []      #Loop to convert the data 
        for obs in observations:
            converted.append(to_price(series["id"], obs))   #Clean up observation and add it to the list 
        all_prices.extend(converted)            #Add the prices to the master list   
        latest_valid = None             #Find the latest value that isn't None
        for day in reversed(converted): 
            if day["value"] is not None:
                latest_valid = day
                break
                
        missing_count = sum(1 for day in converted if day["value"] is None)      #Count how many values were missing from days
        results.append({        #Adding summary dictionary to results list
            "name": series["name"],
            "latest": latest_valid,
            "total": len(converted),
            "missing": missing_count
        })
        
    return results, all_prices 

def save(prices):
    db = SessionLocal()
    try: 
        count = save_prices(db, prices)
        return count 
    finally: 
        db.close()


def main():
    import sys

    if not FRED_API_KEY:            #Check for the key
        print("ERROR: FRED_API_KEY is missing. Add it to .env file.")
        sys.exit(1)
        
    results, all_prices = fetch_all()       #Fetch the data
    
    try: 
        saved_count = save(all_prices)
        print(f"Saved {saved_count} commodity rows to that database")
    except Exception as e:
        print(f"ERROR: Failed to save commodity data: {e}")
        sys.exit(1)
    failed = False      #Print the summary
    for r in results:
        if r["latest"]:
            print(f"{r['name']}: Latest = {r['latest']['value']} on {r['latest']['date']} | Total = {r['total']} | Missing = {r['missing']}")
        else:
            print(f"{r['name']}: FAILED to fetch data.")
            failed = True
            
    if failed:      #Exit with the right code
        sys.exit(1)
    else:
        sys.exit(0)

if __name__ == "__main__":
    main()

