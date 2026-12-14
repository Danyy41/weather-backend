
import httpx
from fastapi import HTTPException
from fastapi.testclient import TestClient

import app.main as main
import app.places as places

client = TestClient(main.app)


def fake_location(city):
    return {
        "city": city,
        "country": "Canada",
        "latitude": 45.50,
        "longitude": -73.57
    }


def test_location_search(monkeypatch):
    monkeypatch.setattr(main, "get_location", fake_location)

    response = client.get(
        "/location",
        params={"city": "Montreal"}
    )

    assert response.status_code == 200
    assert response.json()["city"] == "Montreal"


def test_current_weather(monkeypatch):
    monkeypatch.setattr(main, "get_location", fake_location)

    def fake_weather(latitude, longitude):
        return {
            "temperature": 10
        }

    monkeypatch.setattr(
        main, "get_current_weather", fake_weather
    )

    response = client.get(
        "/weather/current",
        params={"city": "Montreal"}
    )

    assert response.status_code == 200
    assert response.json()["temperature"] == 10


def test_nearby_places(monkeypatch):
    monkeypatch.setattr(main, "get_location", fake_location)

    def fake_places(latitude, longitude):
        return [
            {"title": "Mount Royal"},
            {"title": "Old Montreal"}
        ]

    monkeypatch.setattr(
        main, "get_nearby_places", fake_places
    )

    response = client.get(
        "/location/places",
        params={"city": "Montreal"}
    )

    assert response.status_code == 200
    assert response.json()["total"] == 2


def test_wikipedia_failure(monkeypatch):
    def fake_request(*args, **kwargs):
        raise httpx.ConnectError("Connection failed")

    monkeypatch.setattr(places.httpx, "get", fake_request)
    monkeypatch.setattr(main, "get_location", fake_location)

    response = client.get(
        "/location/places",
        params={"city": "Montreal"}
    )

    assert response.status_code == 502
    assert response.json()["detail"] == (
        "Unable to retrieve nearby places"
    )
