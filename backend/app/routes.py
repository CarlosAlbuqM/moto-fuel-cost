from fastapi import APIRouter

from app import calculations
from app.schemas import MonthlyRequest, MonthlyResponse, TripRequest, TripResponse

router = APIRouter(prefix="/calculate", tags=["calculations"])


@router.post("/trip")
def calculate_trip(data: TripRequest) -> TripResponse:
    total_distance = data.distance_km * 2 if data.round_trip else data.distance_km
    liters = calculations.liters_needed(total_distance, data.km_per_liter)
    cost_per_km = calculations.cost_per_km(data.price_per_liter, data.km_per_liter)
    total_cost = calculations.trip_cost(
        data.distance_km, data.km_per_liter, data.price_per_liter, data.round_trip
    )
    range_km = None
    refuel_stops = None
    if data.tank_liters is not None:
        range_km = round(calculations.tank_range(data.tank_liters, data.km_per_liter), 1)
        refuel_stops = calculations.refuel_stops(total_distance, data.tank_liters, data.km_per_liter)

    return TripResponse(
        total_distance_km=round(total_distance, 1),
        liters=round(liters, 2),
        cost_per_km=round(cost_per_km, 3),
        total_cost=round(total_cost, 2),
        range_km=range_km,
        refuel_stops=refuel_stops,
    )


@router.post("/monthly")
def calculate_monthly(data: MonthlyRequest) -> MonthlyResponse:
    monthly_distance = data.km_per_day * data.days_per_month
    liters = calculations.liters_needed(monthly_distance, data.km_per_liter)
    cost_per_km = calculations.cost_per_km(data.price_per_liter, data.km_per_liter)
    monthly_cost = calculations.monthly_cost(
        data.km_per_day, data.days_per_month, data.km_per_liter, data.price_per_liter
    )

    return MonthlyResponse(
        monthly_distance_km=round(monthly_distance, 1),
        liters=round(liters, 2),
        cost_per_km=round(cost_per_km, 3),
        monthly_cost=round(monthly_cost, 2),
    )