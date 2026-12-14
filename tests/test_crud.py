
from datetime import date, timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

import app.main as main
from app.database import Base, get_db


@pytest.fixture
def client(tmp_path, monkeypatch):
    engine = create_engine(
        f"sqlite:///{(tmp_path / 'test.db').as_posix()}",
        connect_args={"check_same_thread": False}
    )

    TestingSession = sessionmaker(bind=engine)
    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = TestingSession()
        try:
            yield db
        finally:
            db.close()

    def fake_location(city):
        return {
            "city": city,
            "country": "Canada",
            "latitude": 45.50,
            "longitude": -73.57
        }

    def fake_forecast(latitude, longitude, start_date, end_date):
        return {
            "timezone": "America/Toronto",
            "forecast": {
                "time": [start_date.isoformat()],
                "temperature_2m_max": [10],
                "temperature_2m_min": [2]
            }
        }

    monkeypatch.setattr(main, "get_location", fake_location)
    monkeypatch.setattr(main, "get_forecast", fake_forecast)

    main.app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(main.app) as test_client:
            yield test_client
    finally:
        main.app.dependency_overrides.pop(get_db, None)
        engine.dispose()


def test_crud_lifecycle(client):
    params = {
        "city": "Montreal",
        "start_date": (date.today() + timedelta(days=1)).isoformat(),
        "end_date": (date.today() + timedelta(days=1)).isoformat()
    }

    # CREATE
    response = client.post("/records", params=params)
    assert response.status_code == 201
    record_id = response.json()["id"]

    # READ
    response = client.get("/records")
    assert response.status_code == 200
    assert response.json()["total"] == 1
    assert response.json()["records"][0]["city"] == "Montreal"

    # UPDATE
    params["city"] = "Toronto"

    response = client.put(
        f"/records/{record_id}",
        params=params
    )

    assert response.status_code == 200

    response = client.get("/records")
    assert response.json()["records"][0]["city"] == "Toronto"

    # DELETE
    response = client.delete(f"/records/{record_id}")
    assert response.status_code == 200

    response = client.get("/records")
    assert response.json()["total"] == 0


def test_delete_missing_record(client):
    response = client.delete("/records/999")
    assert response.status_code == 404


def test_update_missing_record(client):
    response = client.put(
        "/records/999",
        params={
            "city": "Montreal",
            "start_date": date.today().isoformat(),
            "end_date": date.today().isoformat()
        }
    )

    assert response.status_code == 404

def test_json_export(client):
    tomorrow = (date.today() + timedelta(days=1)).isoformat()

    response = client.post(
        "/records",
        params={
            "city": "Montreal",
            "start_date": tomorrow,
            "end_date": tomorrow
        }
    )

    assert response.status_code == 201

    response = client.get("/records/export/json")

    assert response.status_code == 200
    assert "weather_records.json" in response.headers[
        "content-disposition"
    ]

    data = response.json()

    assert len(data) == 1
    assert data[0]["city"] == "Montreal"


def test_csv_export(client):
    import csv
    import io

    tomorrow = (date.today() + timedelta(days=1)).isoformat()

    response = client.post(
        "/records",
        params={
            "city": "Montreal",
            "start_date": tomorrow,
            "end_date": tomorrow
        }
    )

    assert response.status_code == 201

    response = client.get("/records/export/csv")

    assert response.status_code == 200
    assert "weather_records.csv" in response.headers[
        "content-disposition"
    ]

    rows = list(csv.DictReader(io.StringIO(response.text)))

    assert len(rows) == 1
    assert rows[0]["City"] == "Montreal"
    assert rows[0]["Max Temperature (C)"] == "10"
    assert rows[0]["Min Temperature (C)"] == "2"


def test_empty_json_export(client):
    response = client.get("/records/export/json")

    assert response.status_code == 200
    assert response.json() == []


def test_empty_csv_export(client):
    import csv
    import io

    response = client.get("/records/export/csv")

    assert response.status_code == 200

    reader = csv.DictReader(io.StringIO(response.text))

    assert "City" in reader.fieldnames
    assert list(reader) == []

