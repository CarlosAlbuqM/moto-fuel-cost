from pydantic import BaseModel, Field

class TripRequest(BaseModel):
    distance_km: float = Field(ge=0, examples=[100])
    km_per_liter: float = Field(gt=0, examples=[20])
    price_per_liter: float = Field(gt=0, examples=[6.29])
    round_trip: bool = False

class TripResponse(BaseModel):
    total_distance_km: float
    liters: float
    cost_per_km: float
    total_cost: float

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
