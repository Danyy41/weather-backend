
from datetime import date, timedelta

import httpx
from fastapi.testclient import TestClient

import app.main as main
import app.geocoding as geocoding

client = TestClient(main.app)


def test_empty_city():
    response = client.get(
        "/location",
        params={"city": ""}
    )

    assert response.status_code == 400


def test_short_city():
    response = client.get(
        "/location",
        params={"city": "A"}
    )

    assert response.status_code == 400


def test_reversed_dates():
    tomorrow = date.today() + timedelta(days=1)
    later = tomorrow + timedelta(days=2)

    response = client.get(
        "/weather/forecast",
        params={
            "city": "Montreal",
            "start_date": later.isoformat(),
            "end_date": tomorrow.isoformat()
        }
    )

    assert response.status_code == 400


def test_missing_forecast_dates():
    response = client.get(
        "/weather/forecast",
        params={"city": "Montreal"}
    )

    assert response.status_code == 422


def test_invalid_record_id():
    response = client.delete("/records/abc")

    assert response.status_code == 422


def test_geocoding_failure(monkeypatch):
    def fake_request(*args, **kwargs):
        raise httpx.ConnectError("Connection failed")

    monkeypatch.setattr(
        geocoding.httpx, "get", fake_request
    )

    response = client.get(
        "/location",
        params={"city": "Montreal"}
    )

    assert response.status_code == 502
