import requests
import sys
from datetime import datetime, timedelta, date
import database
from storage import save_weather

LOCATIONS = [
    {"name": "Des Moines", "lat": 41.5868, "lon": -93.6250},
    {"name": "Midland", "lat": 31.9974, "lon": -102.0779},
    {"name": "Wichita", "lat": 37.6872, "lon": -97.3301}
]

def fetch_daily_weather(latitude, longitude):
    url = "https://api.open-meteo.com/v1/forecast"      #API weather URL
    params = {                  #Parameters
        "latitude": latitude,
        "longitude": longitude,
        "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum",
        "past_days": 7,
        "forecast_days": 0,
        "timezone": "auto"
    }

    try:        #Start of the safety net
        response = requests.get(url, params=params, timeout = 10)       #10 second timeout
        response.raise_for_status()  #Check for 4XX/5XX
        return response.json()          #Return the requested data
    except requests.exceptions.HTTPError as e:          #Catches 4XX/5XX errors
        print(f"HTTP Error: {e}")                           #Print the error
        print(f"Server responded with: {response.text}")    #Reasoning for the error
        return None
    except requests.exceptions.RequestException as e:   #Catches timeout, connectionError, etc. 
        print (f"Network Error: {e}")
        return None 

def to_days(location_name, data):       #Extract parallel JSON arrays & converts to flat dictionary list
    dates = data ["daily"]["time"]
    highs  = data ["daily"]["temperature_2m_max"]
    lows = data ["daily"]["temperature_2m_min"]
    precips = data ["daily"]["precipitation_sum"]
    days = []       #Combined List of flat dictionaries
    for date_str, high, low, precip in zip (dates, highs, lows, precips, strict = True):     #Strict = True, crash if arrays dont match in length
        day_record = {
            "location": location_name,
            "date": date.fromisoformat(date_str),       #Converting the date string to a date object for Postgres
            "high_c": high,
            "low_c": low,
            "precip_mm": precip
        }
        days.append(day_record)     #Adds to the end of the days list
    return days                     #Return the days that were called

def fetch_all(locations):       #Loops through all locations given
    all_days = []
    failed_locations = []       #Tracks which locations failed 
    for loc in locations:
        data = fetch_daily_weather(loc["lat"], loc["lon"])  #Fetch the raw data for this location
        if data is None:        #If it failed, add to the failed list and skip to the next location
            failed_locations.append(loc["name"])
            continue 
        days = to_days(loc["name"], data)
        all_days.extend(days)
    return all_days, failed_locations       #Return successfull and unsuccessful locations

def save(days):     
    db = database.SessionLocal()
    try: 
        count = save_weather(db, days)
        return count
    finally:
        db.close()   

def main():
    print("Fetching weather for all locations...")
    all_days, failed = fetch_all(LOCATIONS)     #successfull and unsuccessful locations
    try:
        saved_count = save(all_days)
        print(f"Saved {saved_count} weather rows to the database.")
    except Exception as e:
        print(f"ERROR: Failed to save weather data: {e}")
        sys.exit(1)
    for day in all_days:              #Print the successful days
        print(f"{day['location']} | {day['date']} | High: {day['high_c']}°C | Low: {day['low_c']}°C | Precip: {day['precip_mm']}mm")
    if failed:                        #Print the failures
        print(f"\nFailed to fetch data for: {', '.join(failed)}")   #Exit with code 1 to signal failure
        sys.exit(1)
    else:
        print("\nAll locations fetched successfully")          #Exit with code 0 to signal success
        sys.exit(0)
if __name__ == "__main__":  #Tell python to run main py() if file is executed direectly
    main()