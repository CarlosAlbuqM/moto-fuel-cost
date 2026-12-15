from datetime import date
from pathlib import Path

import pytest

from app.fuel_prices import average_price, load_prices
from app.schemas import FuelType
from app.text_utils import normalize_text

SAMPLE_FILE = Path(__file__).parent / "fixtures" / "anp_sample.csv"


@pytest.fixture
def prices():
    return load_prices(SAMPLE_FILE)


def test_normalize_text_removes_accents_and_spaces():
    assert normalize_text(" Maceió ") == "MACEIO"


def test_load_prices_renames_columns_and_parses_values(prices):
    assert list(prices.columns) == ["state", "city", "product", "collected_at", "price"]
    assert prices["price"].iloc[0] == pytest.approx(6.59)
    assert prices["collected_at"].iloc[0].date() == date(2026, 11, 17)


def test_average_price_for_city(prices):
    result = average_price(prices, state="AL", fuel=FuelType.GASOLINE, city="Maceió")

    assert result.scope == "city"
    assert result.city == "MACEIO"
    assert result.average_price == 6.64
    assert result.sample_size == 2
    assert result.period_start == date(2026, 11, 17)
    assert result.period_end == date(2026, 12, 1)


def test_average_price_falls_back_to_state_when_city_has_no_data(prices):
    result = average_price(prices, state="AL", fuel=FuelType.GASOLINE, city="Marechal Deodoro")

    assert result.scope == "state"
    assert result.city is None
    assert result.average_price == 6.59
    assert result.sample_size == 3


def test_average_price_accepts_lowercase_state(prices):
    result = average_price(prices, state="al", fuel=FuelType.ETHANOL)

    assert result.average_price == 4.89


def test_average_price_returns_none_without_data(prices):
    assert average_price(prices, state="SP", fuel=FuelType.GASOLINE) is None