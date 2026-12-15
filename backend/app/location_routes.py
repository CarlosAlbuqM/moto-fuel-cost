from fastapi import APIRouter, HTTPException

from app import locations
from app.schemas import State

router = APIRouter(prefix="/locations", tags=["locations"])


@router.get("/states")
def list_states() -> list[State]:
    return [
        State(code=code, name=data["name"])
        for code, data in locations.load_municipalities().items()
    ]


@router.get("/{state}/cities")
def list_cities(state: str) -> list[str]:
    cities = locations.cities_of(state)
    if cities is None:
        raise HTTPException(status_code=404, detail="Unknown state")
    return cities