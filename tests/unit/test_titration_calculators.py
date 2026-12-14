import pytest
from fastapi.testclient import TestClient

from src.backend.api.main import app
from src.modules.chemistry_calculators.titration_calculators import (
    TitrationInputError, calculate_acid_base_titration, calculate_titration_molarity,
    calculate_titration_normality, calculate_equivalent_weight,
    calculate_titration_endpoint_analysis, calculate_unknown_titration_concentration,
    calculate_titration_curve,
)

client = TestClient(app)


def test_acid_base_titration_equivalence_volume():
    result = calculate_acid_base_titration(
        analyte_concentration=0.1, analyte_concentration_unit="M",
        analyte_volume=25, analyte_volume_unit="mL",
        titrant_concentration=0.1, titrant_concentration_unit="M",
        analyte_equivalence_factor=1, titrant_equivalence_factor=1,
        titrant_added_volume=25, titrant_added_volume_unit="mL")
    assert result["equivalence_volume_ml"] == pytest.approx(25)
    assert result["titration_state"] == "equivalence"


def test_acid_base_titration_non_equivalence_state():
    result = calculate_acid_base_titration(
        analyte_concentration=0.1, analyte_concentration_unit="M",
        analyte_volume=25, analyte_volume_unit="mL",
        titrant_concentration=0.1, titrant_concentration_unit="M",
        analyte_equivalence_factor=1, titrant_equivalence_factor=1,
        titrant_added_volume=30)
    assert result["titration_state"] == "titrant_excess"
    assert result["equivalent_excess_mol"] == pytest.approx(0.0005)


def test_titration_molarity_units():
    result = calculate_titration_molarity(amount=2, amount_unit="mmol",
                                          solution_volume=100, volume_unit="mL")
    assert result["molarity_mol_l"] == pytest.approx(0.02)


def test_titration_normality():
    result = calculate_titration_normality(molarity=0.1, molarity_unit="M", n_factor=2)
    assert result["normality_eq_l"] == pytest.approx(0.2)


def test_equivalent_weight_formula_path():
    result = calculate_equivalent_weight(formula="H2SO4", n_factor=2)
    assert result["equivalent_weight_g_eq"] == pytest.approx(49.039, rel=1e-4)


def test_equivalent_weight_user_molar_mass_path():
    result = calculate_equivalent_weight(molar_mass=98.08, n_factor=2)
    assert result["equivalent_weight_g_eq"] == pytest.approx(49.04)


def test_endpoint_analysis_error():
    result = calculate_titration_endpoint_analysis(
        analyte_concentration=0.1, analyte_concentration_unit="M",
        analyte_volume=25, analyte_volume_unit="mL",
        titrant_concentration=0.1, titrant_concentration_unit="M",
        analyte_equivalence_factor=1, titrant_equivalence_factor=1,
        endpoint_volume=25.1, endpoint_volume_unit="mL")
    assert result["equivalence_volume_ml"] == pytest.approx(25)
    assert result["endpoint_bias_ml"] == pytest.approx(0.1)
    assert result["relative_endpoint_error_percent"] == pytest.approx(0.4)


def test_unknown_concentration_from_titration():
    result = calculate_unknown_titration_concentration(
        titrant_concentration=0.1, titrant_concentration_unit="M",
        titrant_volume=20, titrant_volume_unit="mL",
        analyte_volume=25, analyte_volume_unit="mL",
        analyte_equivalence_factor=1, titrant_equivalence_factor=1)
    assert result["unknown_concentration_mol_l"] == pytest.approx(0.08)


def test_strong_acid_strong_base_curve():
    result = calculate_titration_curve(
        curve_type="strong_acid_strong_base",
        analyte_concentration=0.1, analyte_concentration_unit="M",
        analyte_volume=25, analyte_volume_unit="mL",
        titrant_concentration=0.1, titrant_concentration_unit="M",
        points=81)
    assert len(result["points"]) == 81
    assert result["equivalence_volume_ml"] == pytest.approx(25)
    assert result["points"][0]["ph"] == pytest.approx(1.0, abs=0.02)
    assert result["points"][40]["ph"] == pytest.approx(7.0, abs=0.05)
    assert result["points"][-1]["ph"] > 12


def test_weak_acid_strong_base_curve():
    result = calculate_titration_curve(
        curve_type="weak_acid_strong_base",
        analyte_concentration=0.1, analyte_concentration_unit="M",
        analyte_volume=25, analyte_volume_unit="mL",
        titrant_concentration=0.1, titrant_concentration_unit="M",
        ka=1.8e-5, points=81)
    assert len(result["points"]) == 81
    assert result["points"][0]["ph"] == pytest.approx(2.88, abs=0.04)
    assert result["points"][40]["ph"] > 7
    assert result["points"][-1]["ph"] > 12


@pytest.mark.parametrize("call", [
    lambda: calculate_titration_molarity(amount=0, amount_unit="mol", solution_volume=1, volume_unit="L"),
    lambda: calculate_titration_normality(molarity=0.1, molarity_unit="M", n_factor=0),
    lambda: calculate_equivalent_weight(formula="H2SO4", n_factor=0),
    lambda: calculate_equivalent_weight(formula="H2SO4", molar_mass=98, n_factor=2),
    lambda: calculate_titration_curve(curve_type="unsupported", analyte_concentration=0.1,
        analyte_concentration_unit="M", analyte_volume=25, analyte_volume_unit="mL",
        titrant_concentration=0.1, titrant_concentration_unit="M"),
])
def test_invalid_titration_inputs(call):
    with pytest.raises((TitrationInputError, ValueError)):
        call()


def test_api_acid_base_titration():
    response = client.post("/api/v1/calculators/titration/acid-base", json={
        "analyte_concentration": 0.1, "analyte_concentration_unit": "M",
        "analyte_volume": 25, "analyte_volume_unit": "mL",
        "titrant_concentration": 0.1, "titrant_concentration_unit": "M",
        "analyte_equivalence_factor": 1, "titrant_equivalence_factor": 1,
        "titrant_added_volume": 25, "titrant_added_volume_unit": "mL"})
    assert response.status_code == 200
    assert response.json()["result"]["equivalence_volume_ml"] == pytest.approx(25)


def test_api_molarity_normality_equivalent_weight():
    a = client.post("/api/v1/calculators/titration/molarity", json={
        "amount": 2, "amount_unit": "mmol", "solution_volume": 100, "volume_unit": "mL"})
    b = client.post("/api/v1/calculators/titration/normality", json={
        "molarity": 0.1, "molarity_unit": "M", "n_factor": 2})
    c = client.post("/api/v1/calculators/titration/equivalent-weight", json={
        "formula": "H2SO4", "n_factor": 2})
    assert a.status_code == b.status_code == c.status_code == 200
    assert a.json()["result"]["molarity_mol_l"] == pytest.approx(0.02)
    assert b.json()["result"]["normality_eq_l"] == pytest.approx(0.2)
    assert c.json()["result"]["equivalent_weight_g_eq"] == pytest.approx(49.039, rel=1e-4)


def test_api_endpoint_and_unknown_concentration():
    endpoint = client.post("/api/v1/calculators/titration/endpoint-analysis", json={
        "analyte_concentration": 0.1, "analyte_concentration_unit": "M",
        "analyte_volume": 25, "analyte_volume_unit": "mL",
        "titrant_concentration": 0.1, "titrant_concentration_unit": "M",
        "analyte_equivalence_factor": 1, "titrant_equivalence_factor": 1,
        "endpoint_volume": 25.1, "endpoint_volume_unit": "mL"})
    unknown = client.post("/api/v1/calculators/titration/unknown-concentration", json={
        "titrant_concentration": 0.1, "titrant_concentration_unit": "M",
        "titrant_volume": 20, "titrant_volume_unit": "mL",
        "analyte_volume": 25, "analyte_volume_unit": "mL",
        "analyte_equivalence_factor": 1, "titrant_equivalence_factor": 1})
    assert endpoint.status_code == unknown.status_code == 200
    assert endpoint.json()["result"]["endpoint_bias_ml"] == pytest.approx(0.1)
    assert unknown.json()["result"]["unknown_concentration_mol_l"] == pytest.approx(0.08)


def test_api_curve_points():
    response = client.post("/api/v1/calculators/titration/curve", json={
        "curve_type": "strong_acid_strong_base",
        "analyte_concentration": 0.1, "analyte_concentration_unit": "M",
        "analyte_volume": 25, "analyte_volume_unit": "mL",
        "titrant_concentration": 0.1, "titrant_concentration_unit": "M",
        "points": 41})
    assert response.status_code == 200
    assert len(response.json()["result"]["points"]) == 41


def test_api_rejects_extra_fields():
    response = client.post("/api/v1/calculators/titration/normality", json={
        "molarity": 0.1, "molarity_unit": "M", "n_factor": 1, "extra": 5})
    assert response.status_code == 422
