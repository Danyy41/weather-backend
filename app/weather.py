import httpx
from fastapi import HTTPException

WEATHER_URL = "https://api.open-meteo.com/v1/forecast"


def get_current_weather(latitude: float, longitude: float):
    try:
        response = httpx.get(
            WEATHER_URL,
            params={
                "latitude": latitude,
                "longitude": longitude,
                "current": (
                    "temperature_2m,"
                    "relative_humidity_2m,"
                    "apparent_temperature,"
                    "wind_speed_10m,"
                    "weather_code"
                ),
                "timezone": "auto"
            },
            timeout=10.0
        )

        response.raise_for_status()
        data = response.json()

        return {
            "timezone": data["timezone"],
            "weather": data["current"],
            "units": data["current_units"]
        }

    except (httpx.HTTPError, ValueError, KeyError):
        raise HTTPException(
            status_code=502,
            detail="Weather service unavailable"
        )