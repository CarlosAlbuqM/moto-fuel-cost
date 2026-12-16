from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_calculate_trip_one_way():
    payload = {"distance_km": 100, "km_per_liter": 20, "price_per_liter": 6.00}

    response = client.post("/calculate/trip", json=payload)

    assert response.status_code == 200
    assert response.json() == {
        "total_distance_km": 100.0,
        "liters": 5.0,
        "cost_per_km": 0.3,
        "total_cost": 30.0,
        "range_km": None,
        "refuel_stops": None,
    }


def test_calculate_trip_round_trip():
    payload = {"distance_km": 100, "km_per_liter": 20, "price_per_liter": 6.00, "round_trip": True}

    response = client.post("/calculate/trip", json=payload)

    assert response.status_code == 200
    assert response.json()["total_distance_km"] == 200.0
    assert response.json()["total_cost"] == 60.0


def test_calculate_monthly():
    payload = {"km_per_day": 40, "days_per_month": 22, "km_per_liter": 20, "price_per_liter": 6.00}

    response = client.post("/calculate/monthly", json=payload)

    assert response.status_code == 200
    assert response.json() == {
        "monthly_distance_km": 880.0,
        "liters": 44.0,
        "cost_per_km": 0.3,
        "monthly_cost": 264.0,
    }


def test_calculate_trip_rejects_zero_consumption():
    payload = {"distance_km": 100, "km_per_liter": 0, "price_per_liter": 6.00}

    response = client.post("/calculate/trip", json=payload)

    assert response.status_code == 422


def test_calculate_trip_rejects_missing_field():
    payload = {"distance_km": 100, "km_per_liter": 20}

    response = client.post("/calculate/trip", json=payload)

    assert response.status_code == 422

def test_frontend_is_served():
    response = client.get("/")

    assert response.status_code == 200
    assert "Quanto custa rodar?" in response.text

def test_calculate_trip_with_tank_returns_range_and_stops():
    payload = {"distance_km": 600, "km_per_liter": 20, "price_per_liter": 6.00, "tank_liters": 15}

    response = client.post("/calculate/trip", json=payload)

    assert response.status_code == 200
    assert response.json()["range_km"] == 300.0
    assert response.json()["refuel_stops"] == 2