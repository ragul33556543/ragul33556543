"""Smoke tests for the Smart Farming Assistant REST API."""
from __future__ import annotations

import io

import pytest
from PIL import Image

from backend.app import create_app


@pytest.fixture()
def client():
    app = create_app()
    app.config.update(TESTING=True)
    with app.test_client() as test_client:
        yield test_client


def _leaf_image() -> io.BytesIO:
    buffer = io.BytesIO()
    Image.new("RGB", (128, 128), (40, 120, 50)).save(buffer, format="PNG")
    buffer.seek(0)
    return buffer


def test_health(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.get_json()["status"] == "ok"


def test_crop_recommendation(client):
    response = client.post("/api/crop/recommend", json={
        "N": 80, "P": 40, "K": 40, "ph": 6.5,
        "temperature": 28, "humidity": 75, "rainfall": 180,
    })
    assert response.status_code == 200
    body = response.get_json()
    assert body["recommended_crop"]
    assert 0 <= body["confidence"] <= 100
    assert body["alternatives"]


def test_crop_recommendation_validation(client):
    response = client.post("/api/crop/recommend", json={"N": "abc", "ph": 99})
    assert response.status_code == 400
    assert "N" in response.get_json()["errors"]


def test_irrigation_recommendation(client):
    response = client.post("/api/irrigation/recommend", json={
        "crop": "tomato", "soil_type": "sandy", "soil_moisture": 25,
        "temperature": 32, "humidity": 55, "rainfall_forecast": 2,
        "crop_stage": "flowering", "field_size": 1,
    })
    assert response.status_code == 200
    body = response.get_json()
    assert body["irrigation_required"] is True
    assert body["recommended_method"] in {
        "Drip Irrigation", "Sprinkler Irrigation", "Surface/Flood Irrigation", "Furrow Irrigation",
    }


def test_irrigation_skips_when_rain_expected(client):
    response = client.post("/api/irrigation/recommend", json={
        "crop": "tomato", "soil_type": "loamy", "soil_moisture": 20,
        "temperature": 27, "rainfall_forecast": 60, "crop_stage": "vegetative",
    })
    assert response.get_json()["irrigation_required"] is False


def test_disease_prediction(client):
    response = client.post(
        "/api/disease/predict",
        data={"image": (_leaf_image(), "leaf.png")},
        content_type="multipart/form-data",
    )
    assert response.status_code == 200
    body = response.get_json()
    assert body["disease"]
    assert body["disclaimer"]


def test_disease_rejects_non_image(client):
    response = client.post(
        "/api/disease/predict",
        data={"image": (io.BytesIO(b"not an image"), "notes.txt")},
        content_type="multipart/form-data",
    )
    assert response.status_code == 400


def test_weather_and_history(client):
    assert client.get("/api/weather").status_code == 200
    assert client.get("/api/weather?location=unknown-place").status_code == 404
    history = client.get("/api/history").get_json()
    assert set(history) == {"crop", "disease", "irrigation"}
    assert client.get("/api/crops").status_code == 200
