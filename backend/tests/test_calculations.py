import pytest

from app.calculations import (
    cost_per_km,
    liters_needed,
    monthly_cost,
    refuel_stops,
    tank_range,
    trip_cost,
)


def test_cost_per_km():
    assert cost_per_km(price_per_liter=6.00, km_per_liter=20) == pytest.approx(0.30)


def test_liters_needed(): 
    assert liters_needed(distance_km=100, km_per_liter=20) == pytest.approx(5.0)


def test_trip_cost_one_way():
    assert trip_cost(distance_km=100, km_per_liter=20, price_per_liter=6.00) == pytest.approx(30.00)


def test_trip_cost_round_trip():
    result = trip_cost(distance_km=100, km_per_liter=20, price_per_liter=6.00, round_trip=True)
    assert result == pytest.approx(60.00)


def test_monthly_cost():
    result = monthly_cost(km_per_day=40, days_per_month=22, km_per_liter=20, price_per_liter=6.00)
    assert result == pytest.approx(264.00)


@pytest.mark.parametrize(
    ("price_per_liter", "km_per_liter"),
    [(6.00, 0), (6.00, -5), (0, 20), (-1, 20)],
)
def test_cost_per_km_rejects_invalid_values(price_per_liter, km_per_liter):
    with pytest.raises(ValueError):
        cost_per_km(price_per_liter, km_per_liter)


def test_trip_cost_rejects_negative_distance():
    with pytest.raises(ValueError):
        trip_cost(distance_km=-10, km_per_liter=20, price_per_liter=6.00)


def test_monthly_cost_rejects_invalid_days():
    with pytest.raises(ValueError):
        monthly_cost(km_per_day=40, days_per_month=32, km_per_liter=20, price_per_liter=6.00)

def test_tank_range():
    assert tank_range(tank_liters=15, km_per_liter=20) == pytest.approx(300.0)


@pytest.mark.parametrize(
    ("distance_km", "expected_stops"),
    [(0, 0), (250, 0), (270, 0), (271, 1), (540, 1), (541, 2)],
)
def test_refuel_stops_keeps_a_fuel_reserve(distance_km, expected_stops):
    # 15 L x 20 km/l = 300 km; keeping a 10% reserve leaves 270 km per tank
    assert refuel_stops(distance_km, tank_liters=15, km_per_liter=20) == expected_stops