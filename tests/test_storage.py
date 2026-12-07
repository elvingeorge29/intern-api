import pytest 
from datetime import date
from storage import save_weather, save_prices
from models import DailyWeather, CommodityPrice
from sqlalchemy import text

pytestmark = pytest.mark.usefixtures("setup_database", "clean_db")      #Run setup_db to create tables

def test_save_weather_inserts_rows(db):         #Saving weather inserts new row
    days = [                                    #Fake Weather data
        {"location": "Test City", "date": date(2026, 11, 20), "high_c": 10.0, "low_c": 5.0, "precip_mm": 0.0}
    ]
    count = save_weather(db, days)              #Call function to test 
    assert count == 1                           #Check that it returns 1 row 
    result = db.query(DailyWeather).filter_by(location_name = "Test City", date = date(2026, 11, 20)).first()
    assert result is not None                   #Check that row exists 
    assert result.temperature_2m_max == 10.0    #Check that the value is correct 

def test_save_weather_does_not_duplicate(db):   #Saving weather does not duplicate data
    days = [
        {"location": "Test City", "date": date(2026, 11, 20), "high_c": 10.0, "low_c": 5.0, "precip_mm": 0.0},
    ]
    save_weather(db, days)                      #Save once 
    save_weather(db, days)                      #Save again with the same data 
    count = db.query(DailyWeather).count()      #Count the rows in the table 
    assert count == 1                           #Still only one row exists (No duplicates)

def test_save_weather_updates_existing(db):     #Saving weather updates existing data
    days_old = [                                #Fake original weather data 
        {"location": "Test City", "date": date(2026, 11, 20), "high_c": 10.0, "low_c": 5.0, "precip_mm": 0.0},
    ]
    days_new = [                                #Fake new weather data
        {"location": "Test City", "date": date(2026, 11, 20), "high_c": 15.0, "low_c": 7.0, "precip_mm": 1.0},
    ]
    save_weather(db, days_old)                  #Save the original data 
    save_weather(db, days_new)                  #Save the new data over the original data
    result = db.query(DailyWeather).filter_by(location_name="Test City", date=date(2026, 11, 20)).first()
    assert result.temperature_2m_max == 15.0    #Check that the value was updated

def test_save_weather_empty_list(db):           #Saving an empty list returns nothing
    count = save_weather(db, [])                #Call the empty list function 
    assert count == 0                           #Check that it returns zero (nothing)
    assert db.query(DailyWeather).count() == 0  #Check that the table is still empty

def test_save_prices_inserts_rows(db):          #Saving prices inserts rows 
    prices = [                                  #Fake Prices data 
        {"series_id": "DCOILWTICO", "date": date(2026, 11, 20), "value": 80.00},
    ]
    count = save_prices(db, prices)             #Call the function to test 
    assert count == 1                           #Check that 1 row is return
    result = db.query(CommodityPrice).filter_by(series_id="DCOILWTICO", date=date(2026, 11, 20)).first()
    assert result is not None                   #Check that row exists 
    assert result.value == 80.00                #Check that value is correct 

def test_save_prices_does_not_duplicate(db):    #Saving prices does not duplicate data 
    prices = [                                  #Fake price data
        {"series_id": "DCOILWTICO", "date": date(2026, 11, 20), "value": 80.00},
    ]
    save_prices(db, prices)                     #Save once 
    save_prices(db, prices)                     #Save again with same data 
    count = db.query(CommodityPrice).count()    #Count the rows in the table 
    assert count == 1                           #Check that there's one row 

def test_save_prices_updates_existing(db):      #Saving price updates existing data 
    prices_old = [                              #Original price data 
        {"series_id": "DCOILWTICO", "date": date(2026, 11, 20), "value": 80.00},
    ]
    prices_new = [                              #New price data 
        {"series_id": "DCOILWTICO", "date": date(2026, 11, 20), "value": 85.00},
    ]
    save_prices(db, prices_old)                 #Save the old price data 
    save_prices(db, prices_new)                 #Save the new price data 
    result = db.query(CommodityPrice).filter_by(series_id="DCOILWTICO", date=date(2026, 11, 20)).first()
    assert result.value == 85.00                #Check that the value was updated 

def test_save_prices_missing_value(db):         #A missing price is stored as null
    prices = [                                  #Fake price data 
        {"series_id": "DCOILWTICO", "date": date(2026, 11, 20), "value": None},
    ]
    save_prices(db, prices)                     #Save once
    result = db.query(CommodityPrice).filter_by(series_id="DCOILWTICO", date=date(2026, 11, 20)).first()
    assert result.value is None                 #Check that the value is NULL

def test_save_weather_commits(db):                          #Check the data is actually committed
    days = [                                                #Create fake weather data
        {"location": "Test City", "date": date(2026, 11, 20), "high_c": 10.0, "low_c": 5.0, "precip_mm": 0.0},
    ]
    save_weather(db, days)      #Save the data

    #Proves the data was committed to the database, not just visible in the current session
    with db.get_bind().connect() as conn:
        result = conn.execute(text("SELECT COUNT(*) FROM daily_weather WHERE location_name = 'Test City'")).scalar()
    assert result == 1                             #Check that the row was committed

def test_save_prices_commits(db):                           #Ensure the data is actually committed
    prices = [                                              #Create fake price data
        {"series_id": "DCOILWTICO", "date": date(2026, 11, 20), "value": 80.00},
    ]
    save_prices(db, prices)     #Save the data

    with db.get_bind().connect() as conn:
        result = conn.execute(text("SELECT COUNT(*) FROM commodity_prices WHERE series_id = 'DCOILWTICO'")).scalar()
    assert result == 1                              #Check that the row was committed

def test_save_weather_last_written_changes(db):
    days = [{"location": "Test City", "date": date(2026, 11, 20), "high_c": 10.0, "low_c": 5.0, "precip_mm": 0.0}]
    save_weather(db, days)
    result_1 = db.query(DailyWeather).filter_by(location_name="Test City", date=date(2026, 11, 20)).first()
    original_last_written = result_1.last_written
    save_weather(db, days)
    db.refresh(result_1)
    assert original_last_written != result_1.last_written