from fastapi.testclient import TestClient
from src.backend.api.main import app

client = TestClient(app)


def test_theoretical_yield_endpoint():
    response = client.post("/api/v1/calculators/theoretical-yield", json={
        "equation":"2H2 + O2 -> 2H2O",
        "reactant_amounts":[{"formula":"H2","quantity":4,"unit":"mol"},{"formula":"O2","quantity":1,"unit":"mol"}],
        "product_formula":"H2O"
    })
    assert response.status_code == 200
    assert response.json()["theoretical_amount_mol"] == 2


def test_percentage_yield_endpoint():
    response = client.post("/api/v1/calculators/percentage-yield", json={
        "equation":"2H2 + O2 -> 2H2O",
        "reactant_amounts":[{"formula":"H2","quantity":4,"unit":"mol"},{"formula":"O2","quantity":1,"unit":"mol"}],
        "product_formula":"H2O","actual_quantity":30,"actual_unit":"g"
    })
    assert response.status_code == 200
    assert 83 < response.json()["percentage_yield"] < 84


def test_balance_equation_endpoint():
    response = client.post("/api/v1/calculators/balance-equation", json={"equation":"Fe + O2 -> Fe2O3"})
    assert response.status_code == 200
    assert response.json()["balanced_equation"] == "4 Fe + 3 O2 -> 2 Fe2O3"


def test_balance_equation_rejects_extra_fields():
    response = client.post("/api/v1/calculators/balance-equation", json={"equation":"H2 + O2 -> H2O","extra":1})
    assert response.status_code == 422
