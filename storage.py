#File that handles database write; upsert data and 
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session
from sqlalchemy import func
from models import DailyWeather, CommodityPrice

def save_weather(db: Session, days: list) -> int:
    if not days:
        return 0
        
    values = [
        {
            "location_name": d["location"],
            "date": d["date"],
            "temperature_2m_max": d["high_c"],
            "temperature_2m_min": d["low_c"],
            "precipitation_mm": d["precip_mm"]
        }
        for d in days
    ]
    
    stmt = insert(DailyWeather).values(values)
    stmt = stmt.on_conflict_do_update(
        index_elements=["location_name", "date"],
        set_={
            "temperature_2m_max": stmt.excluded.temperature_2m_max,
            "temperature_2m_min": stmt.excluded.temperature_2m_min,
            "precipitation_mm": stmt.excluded.precipitation_mm,
            "last_written": func.now()
        }
    )
    
    db.execute(stmt)
    db.commit()
    return len(values)

def save_prices(db: Session, prices: list) -> int:
    if not prices:
        return 0
        
    values = [
        {
            "series_id": p["series_id"],
            "date": p["date"],
            "value": p["value"]
        }
        for p in prices
    ]
    
    stmt = insert(CommodityPrice).values(values)
    stmt = stmt.on_conflict_do_update(
        index_elements=["series_id", "date"],
        set_={
            "value": stmt.excluded.value,
            "last_written": func.now()
        }
    )
    
    db.execute(stmt)
    db.commit()
    return len(values)