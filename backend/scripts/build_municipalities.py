"""Download the official list of Brazilian municipalities from IBGE.

Run from the backend folder:  python -m scripts.build_municipalities
"""

import json
from pathlib import Path

import httpx

from app.text_utils import normalize_text

IBGE_URL = "https://servicodados.ibge.gov.br/api/v1/localidades"
OUTPUT_FILE = Path(__file__).resolve().parent.parent / "app" / "reference" / "municipalities.json"


def fetch_json(url: str):
    response = httpx.get(url, timeout=30)
    response.raise_for_status()
    return response.json()


def main() -> None:
    states = fetch_json(f"{IBGE_URL}/estados")
    result = {}

    for state in sorted(states, key=lambda item: normalize_text(item["nome"])):
        code = state["sigla"]
        cities = fetch_json(f"{IBGE_URL}/estados/{code}/municipios")
        names = sorted((city["nome"] for city in cities), key=normalize_text)
        result[code] = {"name": state["nome"], "cities": names}
        print(f"{code}: {len(names)} municipalities")

    OUTPUT_FILE.parent.mkdir(exist_ok=True)
    OUTPUT_FILE.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")

    total = sum(len(state["cities"]) for state in result.values())
    print(f"Saved {total} municipalities to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()