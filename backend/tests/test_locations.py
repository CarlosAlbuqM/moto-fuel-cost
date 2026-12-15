from fastapi.testclient import TestClient

from app.locations import cities_of, is_city_in_state
from app.main import app

client = TestClient(app)


def test_city_belongs_to_its_state():
    assert is_city_in_state("Maceió", "AL")


def test_city_does_not_belong_to_another_state():
    assert not is_city_in_state("Maceió", "SP")


def test_city_check_ignores_accents_and_case():
    assert is_city_in_state("maceio", "al")


def test_cities_with_same_name_in_different_states():
    assert is_city_in_state("Bom Jesus", "PI")
    assert is_city_in_state("Bom Jesus", "RS")


def test_unknown_state_has_no_cities():
    assert cities_of("XX") is None


def test_list_states():
    response = client.get("/locations/states")

    assert response.status_code == 200
    assert {"code": "AL", "name": "Alagoas"} in response.json()


def test_list_cities_of_state():
    response = client.get("/locations/AL/cities")

    assert response.status_code == 200
    assert "Maceió" in response.json()
    assert "Marechal Deodoro" in response.json()


def test_list_cities_of_unknown_state():
    response = client.get("/locations/XX/cities")

    assert response.status_code == 404