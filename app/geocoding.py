import httpx
from fastapi import HTTPException

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"


def get_location(city: str):
    city = city.strip()

    if len(city) < 2:
        raise HTTPException(
            status_code=400,
            detail="Enter a valid location"
        )

    try:
        response = httpx.get(
            GEOCODING_URL,
            params={
                "name": city,
                "count": 1,
                "language": "en",
                "format": "json"
            },
            timeout=10.0
        )

        response.raise_for_status()
        data = response.json()

    except (httpx.HTTPError, ValueError):
        raise HTTPException(
            status_code=502,
            detail="Location service unavailable"
        )

    if not data.get("results"):
        raise HTTPException(
            status_code=404,
            detail="Location not found"
        )

    location = data["results"][0]

    return {
        "city": location["name"],
        "country": location.get("country"),
        "latitude": location["latitude"],
        "longitude": location["longitude"]
    }