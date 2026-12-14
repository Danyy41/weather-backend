from datetime import date, timedelta

import httpx
from fastapi import HTTPException

FORECAST_URL = "https://api.open-meteo.com/v1/forecast"


def validate_dates(start_date: date, end_date: date):
    today = date.today()
    latest_date = today + timedelta(days=6)

    if start_date > end_date:
        raise HTTPException(
            status_code=400,
            detail="Start date must be before or equal to end date"
        )

    if start_date < today:
        raise HTTPException(
            status_code=400,
            detail="Past dates are not supported yet"
        )

    if end_date > latest_date:
        raise HTTPException(
            status_code=400,
            detail="Date exceeds the supported forecast range"
        )


def get_forecast(latitude, longitude, start_date, end_date):
    validate_dates(start_date, end_date)

    try:
        response = httpx.get(
            FORECAST_URL,
            params={
                "latitude": latitude,
                "longitude": longitude,
                "start_date": start_date.isoformat(),
                "end_date": end_date.isoformat(),
                "daily": (
                    "temperature_2m_max,"
                    "temperature_2m_min"
                ),
                "timezone": "auto"
            },
            timeout=10.0
        )

        response.raise_for_status()
        data = response.json()

        return {
            "timezone": data["timezone"],
            "forecast": data["daily"],
            "units": data["daily_units"]
        }

    except (httpx.HTTPError, ValueError, KeyError):
        raise HTTPException(
            status_code=502,
            detail="Forecast service unavailable"
        )