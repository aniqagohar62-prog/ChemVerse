from fastapi.testclient import TestClient
from src.backend.api.main import app

client = TestClient(app)


def payload():
    return {
        "equation": "2H2 + O2 -> 2H2O",
        "reactant_amounts": [
            {"formula": "H2", "quantity": 4, "unit": "mol"},
            {"formula": "O2", "quantity": 1, "unit": "mol"},
        ],
    }


def test_limiting_reagent_endpoint():
    response = client.post("/api/v1/calculators/limiting-reagent", json=payload())
    assert response.status_code == 200
    result = response.json()
    assert result["mode"] == "limiting_reagent"
    assert result["limiting_reagents"] == ["O2"]
    assert result["products"][0]["theoretical_amount_mol"] == 2


def test_excess_reagent_endpoint():
    response = client.post("/api/v1/calculators/excess-reagent", json=payload())
    assert response.status_code == 200
    result = response.json()
    assert result["mode"] == "excess_reagent"
    assert result["reactants"][0]["remaining_mol"] == 2
    assert result["reactants"][0]["remaining_mass_g"] > 4


def test_unbalanced_equation_returns_422():
    data = payload()
    data["equation"] = "H2 + O2 -> H2O"
    response = client.post("/api/v1/calculators/limiting-reagent", json=data)
    assert response.status_code == 422


def test_extra_fields_return_422():
    data = payload()
    data["unexpected"] = True
    response = client.post("/api/v1/calculators/excess-reagent", json=data)
    assert response.status_code == 422
