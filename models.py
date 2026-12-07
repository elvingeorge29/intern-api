#Blueprint that defines the Book Class 
from sqlalchemy import Column, Integer, String, Float, Date, DateTime, func
from database import Base

class Book(Base):
    __tablename__ = "books"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    author = Column(String, nullable=False)

class DailyWeather(Base):
    __tablename__ = "daily_weather"

    location_name = Column (String, primary_key = True) #Composite Primary Key
    date = Column (Date, primary_key = True )

    temperature_2m_max = Column (Float)     #Max Temp data 
    temperature_2m_min = Column (Float)     #Min Temp data 
    precipitation_mm = Column (Float)          #Rainfall data 

    last_written = Column(DateTime(timezone = True), server_default = func.now())       #When the row was last written

class CommodityPrice(Base):
    __tablename__ = "commodity_prices"

    series_id = Column(String, primary_key = True)  #Composite Primary Key
    date = Column(Date, primary_key = True)

    value = Column(Float(precision=53))       #Commidity Value Data 

    last_written = Column(DateTime(timezone = True), server_default = func.now())   #When row was last written