import pytest
from fastapi.testclient import TestClient

from src.backend.api.main import app

client = TestClient(app)


def test_mass_to_mass_full_api_response():
    response = client.post("/api/v1/calculators/mass-to-mass", json={
        "equation": "2H2 + O2 -> 2H2O",
        "basis_reactant": "H2",
        "input_mass": 4.032,
        "input_mass_unit": "g",
    })
    assert response.status_code == 200
    result = response.json()
    assert result["balanced_equation"] == "2 H2 + O2 -> 2 H2O"
    assert result["reactants"][0]["mass_g"] == 4.032
    assert result["reactants"][1]["mass_g"] == pytest.approx(31.998, rel=1e-8)
    assert result["products"][0]["mass_g"] == pytest.approx(36.03, rel=1e-8)


def test_mass_to_mass_unbalanced_reaction_returns_422():
    response = client.post("/api/v1/calculators/mass-to-mass", json={
        "equation": "H2 + O2 -> H2O",
        "basis_reactant": "H2",
        "input_mass": 4,
        "input_mass_unit": "g",
    })
    assert response.status_code == 422

