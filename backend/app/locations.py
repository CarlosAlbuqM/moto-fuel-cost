import json
from functools import lru_cache
from pathlib import Path

from app.text_utils import normalize_text

MUNICIPALITIES_FILE = Path(__file__).resolve().parent / "reference" / "municipalities.json"

@lru_cache
def load_municipalities() -> dict[str, dict]:
    return json.loads(MUNICIPALITIES_FILE.read_text(encoding="utf-8"))


def cities_of(state: str) -> list[str] | None:
    data = load_municipalities().get(normalize_text(state))
    return data["cities"] if data else None


def is_city_in_state(city: str, state: str) -> bool:
    cities = cities_of(state)
    if cities is None:
        return False
    target = normalize_text(city)
    return any(normalize_text(name) == target for name in cities)