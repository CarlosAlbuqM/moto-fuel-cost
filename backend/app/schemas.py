from datetime import date
from enum import StrEnum
from typing import Literal

from pydantic import BaseModel, Field

class TripRequest(BaseModel):
    distance_km: float = Field(ge=0, examples=[100])
    km_per_liter: float = Field(gt=0, examples=[20])
    price_per_liter: float = Field(gt=0, examples=[6.29])
    round_trip: bool = False
    tank_liters: float | None = Field(default=None, gt=0, examples=[18])

class TripResponse(BaseModel):
    total_distance_km: float
    liters: float
    cost_per_km: float
    total_cost: float
    range_km: float | None = None
    refuel_stops: int | None = None

class MonthlyRequest(BaseModel):
    km_per_day: float = Field(ge=0 , examples=[40])
    days_per_month: float = Field(ge=0, le=31, examples=[22])
    km_per_liter: float = Field(gt=0, examples=[20])
    price_per_liter: float = Field(gt=0, examples=[6.29])

class MonthlyResponse(BaseModel):
    monthly_distance_km: float
    liters: float
    cost_per_km: float
    monthly_cost: float

class FuelType(StrEnum):
    GASOLINE = "gasoline"
    PREMIUM_GASOLINE = "premium_gasoline"
    ETHANOL = "ethanol"

class PriceResponse(BaseModel):
    state: str
    city: str | None
    fuel: FuelType
    scope: Literal["city", "state"]
    average_price: float
    sample_size: int
    period_start: date
    period_end: date

class State(BaseModel):
    code: str
    name: str