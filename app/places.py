
import httpx
from fastapi import HTTPException

WIKIPEDIA_URL = "https://en.wikipedia.org/w/api.php"


def get_nearby_places(latitude: float, longitude: float):
    try:
        response = httpx.get(
            WIKIPEDIA_URL,
            params={
                "action": "query",
                "list": "geosearch",
                "gscoord": f"{latitude}|{longitude}",
                "gsradius": 5000,
                "gslimit": 10,
                "format": "json"
            },
            headers={
                "User-Agent": "DanyWeatherBackend/1.0 (https://github.com/Danyy41)"
            },
            timeout=10
        )

        response.raise_for_status()
        data = response.json()

        return data["query"]["geosearch"]

    except (httpx.HTTPError, ValueError, KeyError) as error:
        print(f"Wikipedia API error: {error}")

        raise HTTPException(
            status_code=502,
            detail="Unable to retrieve nearby places"
        )
