from sqlalchemy import Column, Integer, String, Float, Date, JSON
from app.database import Base


class WeatherRecord(Base):
    __tablename__ = "weather_records"

    id = Column(Integer, primary_key=True, index=True)
    requested_city = Column(String, nullable=False)
    city = Column(String, nullable=False)
    country = Column(String)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    forecast_data = Column(JSON, nullable=False)