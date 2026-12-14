import unicodedata
from functools import lru_cache
from pathlib import Path

import pandas as pd

from app.schemas import FuelType, PriceResponse

DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "anp_gasolina_etanol.csv"

COLUMNS = {
    "Estado - Sigla": "state",
    "Municipio": "city",
    "Produto": "product",
    "Data da Coleta": "collected_at",
    "Valor de Venda": "price",
}

ANP_PRODUCT_NAMES = {
    FuelType.GASOLINE: "GASOLINA",
    FuelType.PREMIUM_GASOLINE: "GASOLINA ADITIVADA",
    FuelType.ETHANOL: "ETANOL",
}


def normalize_text(text: str) -> str:
    without_accents = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    return without_accents.strip().upper()


@lru_cache
def load_prices(path: Path = DATA_FILE) -> pd.DataFrame:
    df = pd.read_csv(path, sep=";", decimal=",", encoding="utf-8-sig", usecols=list(COLUMNS))
    df = df.rename(columns=COLUMNS)
    df["collected_at"] = pd.to_datetime(df["collected_at"], format="%d/%m/%Y")
    return df.dropna(subset=["price"])


def average_price(
    df: pd.DataFrame, state: str, fuel: FuelType, city: str | None = None
) -> PriceResponse | None:
    state = normalize_text(state)
    rows = df[(df["state"] == state) & (df["product"] == ANP_PRODUCT_NAMES[fuel])]
    scope = "state"

    if city:
        city_rows = rows[rows["city"] == normalize_text(city)]
        if not city_rows.empty:
            rows = city_rows
            scope = "city"

    if rows.empty:
        return None

    return PriceResponse(
        state=state,
        city=normalize_text(city) if scope == "city" else None,
        fuel=fuel,
        scope=scope,
        average_price=round(rows["price"].mean(), 2),
        sample_size=len(rows),
        period_start=rows["collected_at"].min().date(),
        period_end=rows["collected_at"].max().date(),
    )