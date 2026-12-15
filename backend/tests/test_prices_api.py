from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.fuel_prices import load_prices
from app.main import app
from app.price_routes import get_price_data

SAMPLE_FILE = Path(__file__).parent / "fixtures" / "anp_sample.csv"


@pytest.fixture
def client():
    app.dependency_overrides[get_price_data] = lambda: load_prices(SAMPLE_FILE)
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_get_price_for_city(client):
    response = client.get("/prices", params={"state": "AL", "city": "Maceió"})

    assert response.status_code == 200
    assert response.json() == {
        "state": "AL",
        "city": "MACEIO",
        "fuel": "gasoline",
        "scope": "city",
        "average_price": 6.64,
        "sample_size": 2,
        "period_start": "2026-11-17",
        "period_end": "2026-12-01",
    }


def test_get_price_for_ethanol(client):
    response = client.get("/prices", params={"state": "AL", "fuel": "ethanol"})

    assert response.status_code == 200
    assert response.json()["average_price"] == 4.89


def test_get_price_returns_404_without_data(client):
    response = client.get("/prices", params={"state": "SP"})

    assert response.status_code == 404


def test_get_price_rejects_invalid_state(client):
    response = client.get("/prices", params={"state": "ALA"})

    assert response.status_code == 422


def test_get_price_rejects_unknown_fuel(client):
    response = client.get("/prices", params={"state": "AL", "fuel": "diesel"})

    assert response.status_code == 422

def test_get_price_rejects_city_from_another_state(client):
    response = client.get("/prices", params={"state": "RS", "city": "Maceió"})

    assert response.status_code == 422


def test_get_price_rejects_unknown_state(client):
    response = client.get("/prices", params={"state": "XX"})

    assert response.status_code == 422


def test_get_price_falls_back_to_state_for_city_without_survey(client):
    response = client.get("/prices", params={"state": "AL", "city": "Marechal Deodoro"})

    assert response.status_code == 200
    assert response.json()["scope"] == "state"
