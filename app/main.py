

import csv
import io
from datetime import date

from fastapi import FastAPI, Depends, HTTPException
from fastapi.responses import JSONResponse, StreamingResponse
from fastapi.encoders import jsonable_encoder
from sqlalchemy.orm import Session

from app.geocoding import get_location
from app.weather import get_current_weather
from app.forecast import get_forecast, validate_dates
from app.database import get_db
from app.models import WeatherRecord
from app.places import get_nearby_places


app = FastAPI(
    title="Weather Backend API",
    description="PM Accelerator Technical Assessment",
    version="1.0.0"
)


@app.get("/")
def home():
    return {"message": "Weather backend is running"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.get("/location")
def search_location(city: str):
    return get_location(city)


@app.get("/weather/current")
def current_weather(city: str):
    location = get_location(city)

    weather = get_current_weather(
        location["latitude"],
        location["longitude"]
    )

    return {
        "location": location,
        **weather
    }


@app.get("/weather/forecast")
def forecast(city: str, start_date: date, end_date: date):
    validate_dates(start_date, end_date)

    location = get_location(city)

    weather = get_forecast(
        location["latitude"],
        location["longitude"],
        start_date,
        end_date
    )

    return {
        "location": location,
        **weather
    }


@app.post("/records", status_code=201)
def create_record(
    city: str,
    start_date: date,
    end_date: date,
    db: Session = Depends(get_db)
):
    validate_dates(start_date, end_date)

    location = get_location(city)

    weather = get_forecast(
        location["latitude"],
        location["longitude"],
        start_date,
        end_date
    )

    record = WeatherRecord(
        requested_city=city,
        city=location.get("city", location.get("name", city)),
        country=location.get("country"),
        latitude=location["latitude"],
        longitude=location["longitude"],
        start_date=start_date,
        end_date=end_date,
        forecast_data=weather
    )

    db.add(record)
    db.commit()
    db.refresh(record)

    return {
        "message": "Weather record saved successfully",
        "id": record.id,
        "location": location,
        "weather": weather
    }


@app.get("/records")
def read_records(db: Session = Depends(get_db)):
    records = db.query(WeatherRecord).all()

    return {
        "total": len(records),
        "records": records
    }


@app.put("/records/{record_id}")
def update_record(
    record_id: int,
    city: str,
    start_date: date,
    end_date: date,
    db: Session = Depends(get_db)
):
    record = db.get(WeatherRecord, record_id)

    if record is None:
        raise HTTPException(
            status_code=404,
            detail="Weather record not found"
        )

    validate_dates(start_date, end_date)

    location = get_location(city)

    weather = get_forecast(
        location["latitude"],
        location["longitude"],
        start_date,
        end_date
    )

    record.requested_city = city
    record.city = location["city"]
    record.country = location.get("country")
    record.latitude = location["latitude"]
    record.longitude = location["longitude"]
    record.start_date = start_date
    record.end_date = end_date
    record.forecast_data = weather

    db.commit()
    db.refresh(record)

    return {
        "message": "Weather record updated successfully",
        "id": record.id,
        "record": record
    }


@app.delete("/records/{record_id}")
def delete_record(
    record_id: int,
    db: Session = Depends(get_db)
):
    record = db.get(WeatherRecord, record_id)

    if record is None:
        raise HTTPException(
            status_code=404,
            detail="Weather record not found"
        )

    db.delete(record)
    db.commit()

    return {
        "message": "Weather record deleted successfully",
        "id": record_id
    }


@app.get("/location/places")
def nearby_places(city: str):
    location = get_location(city)

    places = get_nearby_places(
        location["latitude"],
        location["longitude"]
    )

    return {
        "location": location,
        "total": len(places),
        "places": places
    }


@app.get("/records/export/json")
def export_json(db: Session = Depends(get_db)):
    records = db.query(WeatherRecord).all()

    data = jsonable_encoder(records)

    return JSONResponse(
        content=data,
        headers={
            "Content-Disposition": "attachment; filename=weather_records.json"
        }
    )


@app.get("/records/export/csv")
def export_csv(db: Session = Depends(get_db)):
    records = db.query(WeatherRecord).all()

    output = io.StringIO()
    writer = csv.writer(output)

    writer.writerow([
        "ID",
        "Requested City",
        "City",
        "Country",
        "Latitude",
        "Longitude",
        "Start Date",
        "End Date",
        "Forecast Date",
        "Max Temperature (C)",
        "Min Temperature (C)"
    ])

    for record in records:
        forecast = record.forecast_data.get("forecast", {})

        dates = forecast.get("time", [])
        max_temps = forecast.get("temperature_2m_max", [])
        min_temps = forecast.get("temperature_2m_min", [])

        for i, forecast_date in enumerate(dates):
            writer.writerow([
                record.id,
                record.requested_city,
                record.city,
                record.country,
                record.latitude,
                record.longitude,
                record.start_date,
                record.end_date,
                forecast_date,
                max_temps[i] if i < len(max_temps) else "",
                min_temps[i] if i < len(min_temps) else ""
            ])

    output.seek(0)

    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={
            "Content-Disposition": "attachment; filename=weather_records.csv"
        }
    )

