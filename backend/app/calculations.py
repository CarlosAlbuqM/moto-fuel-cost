"""Fuel cost calculations for motorcycles."""

import math

FUEL_RESERVE = 0.10

def _ensure_positive(value: float, name: str) -> None:
    if value <= 0:
        raise ValueError(f"{name} must be greater than zero")

def _ensure_not_negative(value: float, name:str) -> None:
    if value < 0:
        raise ValueError(f"{name} cannot be negative")

def cost_per_km(price_per_liter: float, km_per_liter: float) -> float:
    _ensure_positive(price_per_liter, "price_per_liter")
    _ensure_positive(km_per_liter, "km_per_liter")
    return price_per_liter / km_per_liter

def liters_needed(distance_km: float, km_per_liter: float) -> float:
    _ensure_not_negative(distance_km, "distance_km")
    _ensure_positive(km_per_liter, "km_per_liter")
    return distance_km / km_per_liter

def trip_cost(
        distance_km: float,
        km_per_liter: float,
        price_per_liter: float,
        round_trip: bool = False,
) -> float:
    _ensure_not_negative(distance_km, "distance_km")
    total_distance = distance_km * 2 if round_trip else distance_km
    return total_distance * cost_per_km(price_per_liter, km_per_liter)

def monthly_cost(
        km_per_day: float,
        days_per_month: int,
        km_per_liter: float,
        price_per_liter: float, 
) -> float:
    _ensure_not_negative(km_per_day, "km_per_day")
    if not 0 <= days_per_month <= 31:
        raise ValueError("days_per_month must be between 0 and 31")
    monthly_distance = km_per_day * days_per_month
    return trip_cost(monthly_distance, km_per_liter, price_per_liter)

def tank_range(tank_liters: float, km_per_liter: float) -> float:
    _ensure_positive(tank_liters, "tank_liters")
    _ensure_positive(km_per_liter, "km_per_liter")
    return tank_liters * km_per_liter


def refuel_stops(distance_km: float, tank_liters: float, km_per_liter: float) -> int:
    _ensure_not_negative(distance_km, "distance_km")
    usable_range = tank_range(tank_liters, km_per_liter) * (1 - FUEL_RESERVE)
    return max(0, math.ceil(distance_km / usable_range) - 1)
