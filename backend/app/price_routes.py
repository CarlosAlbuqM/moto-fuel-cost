from typing import Annotated

import pandas as pd
from fastapi import APIRouter, Depends, HTTPException, Query

from app import fuel_prices, locations
from app.schemas import FuelType, PriceResponse

router = APIRouter(prefix="/prices", tags=["prices"])


def get_price_data() -> pd.DataFrame:
    try:
        return fuel_prices.load_prices()
    except FileNotFoundError:
        raise HTTPException(status_code=503, detail="ANP price data is not available")


@router.get("")
def get_average_price(
    df: Annotated[pd.DataFrame, Depends(get_price_data)],
    state: Annotated[str, Query(min_length=2, max_length=2, examples=["AL"])],
    city: Annotated[str | None, Query(examples=["Maceió"])] = None,
    fuel: FuelType = FuelType.GASOLINE,
) -> PriceResponse:
    if locations.cities_of(state) is None:
        raise HTTPException(status_code=422, detail="Unknown state")
    if city and not locations.is_city_in_state(city, state):
        raise HTTPException(status_code=422, detail=f"{city} is not a municipality of {state.upper()}")
    result = fuel_prices.average_price(df, state, fuel, city)
    if result is None:
        raise HTTPException(status_code=404, detail="No price data for this state and fuel")
    return result