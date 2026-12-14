from fastapi.testclient import TestClient

from src.backend.api.main import app

client = TestClient(app)


def test_strong_acid_endpoint():
    response = client.post("/api/v1/calculators/strong-acid-base", json={
        "kind": "strong_acid", "concentration": 0.1, "unit": "M",
        "equivalents_per_formula_unit": 1,
    })
    assert response.status_code == 200
    assert response.json()["calculated_label"] == "pH"
    assert response.json()["calculated_value"] == 1.0


def test_strong_base_endpoint():
    response = client.post("/api/v1/calculators/strong-acid-base", json={
        "kind": "strong_base", "concentration": 0.1, "unit": "M",
        "equivalents_per_formula_unit": 2,
    })
    assert response.status_code == 200
    assert response.json()["calculated_label"] == "pOH"


def test_weak_acid_endpoint_and_limitations():
    response = client.post("/api/v1/calculators/weak-acid-base", json={
        "kind": "weak_acid", "concentration": 0.1,
        "equilibrium_constant": 1.8e-5, "unit": "M",
    })
    assert response.status_code == 200
    data = response.json()
    assert data["calculated_label"] == "pH"
    assert 0 < data["dissociation_fraction"] < 1
    joined = " ".join(data["notes"]).lower()
    assert "polyprotic" in joined and "buffer" in joined and "mixtures" in joined


def test_weak_base_endpoint():
    response = client.post("/api/v1/calculators/weak-acid-base", json={
        "kind": "weak_base", "concentration": 0.1,
        "equilibrium_constant": 1.8e-5, "unit": "M",
    })
    assert response.status_code == 200
    assert response.json()["calculated_label"] == "pOH"


def test_invalid_equilibrium_constant_rejected():
    response = client.post("/api/v1/calculators/weak-acid-base", json={
        "kind": "weak_acid", "concentration": 0.1, "equilibrium_constant": 0,
    })
    assert response.status_code == 422
