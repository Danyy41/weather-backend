from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_home():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["message"] == "Weather backend is running"


def test_health():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_missing_city():
    response = client.get("/location")

    assert response.status_code == 422


def test_invalid_date():
    response = client.get(
        "/weather/forecast",
        params={
            "city": "Montreal",
            "start_date": "invalid-date",
            "end_date": "2026-12-16"
        }
    )

    assert response.status_code == 422