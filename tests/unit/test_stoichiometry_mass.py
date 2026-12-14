import pytest
from fastapi.testclient import TestClient

from src.backend.api.main import app
from src.modules.chemistry_calculators.stoichiometry_reagents import StoichiometryInputError
from src.modules.chemistry_calculators.stoichiometry_mass import calculate_mass_to_mass_stoichiometry

client = TestClient(app)


def test_calcium_carbonate_mass_to_mass_reference():
    result = calculate_mass_to_mass_stoichiometry("CaCO3 -> CaO + CO2", "CaCO3", 10, "g")
    assert result.input_amount_mol == pytest.approx(10 / 100.086, rel=2e-4)
    assert result.reactants[0].mass_g == pytest.approx(10.0)
    assert result.products[0].mass_g == pytest.approx(5.603, rel=2e-3)
    assert result.products[1].mass_g == pytest.approx(4.397, rel=2e-3)
    assert sum(item.mass_g for item in result.products) == pytest.approx(10.0, rel=2e-3)


def test_hydrogen_oxygen_mass_relationship():
    result = calculate_mass_to_mass_stoichiometry("2H2 + O2 -> 2H2O", "H2", 4.032, "g")
    assert result.input_amount_mol == pytest.approx(2.0, rel=1e-4)
    assert result.reactants[1].mass_g == pytest.approx(32.0, rel=1e-4)
    assert result.products[0].mass_g == pytest.approx(36.03, rel=1e-4)


def test_mass_unit_conversions_are_equivalent():
    mg = calculate_mass_to_mass_stoichiometry("CaCO3 -> CaO + CO2", "CaCO3", 10000, "mg")
    grams = calculate_mass_to_mass_stoichiometry("CaCO3 -> CaO + CO2", "CaCO3", 10, "g")
    kg = calculate_mass_to_mass_stoichiometry("CaCO3 -> CaO + CO2", "CaCO3", 0.01, "kg")
    assert mg.products[0].mass_g == pytest.approx(grams.products[0].mass_g)
    assert kg.products[1].mass_g == pytest.approx(grams.products[1].mass_g)


def test_known_reactant_must_be_on_reactant_side():
    with pytest.raises(StoichiometryInputError, match="reactant side"):
        calculate_mass_to_mass_stoichiometry("CaCO3 -> CaO + CO2", "CaO", 10, "g")


def test_unbalanced_equation_rejected():
    with pytest.raises(StoichiometryInputError, match="not balanced"):
        calculate_mass_to_mass_stoichiometry("CaCO3 -> CaO + CO", "CaCO3", 10, "g")


@pytest.mark.parametrize("mass,unit", [(0, "g"), (-1, "g"), (float("inf"), "g"), (True, "g"), (1, "lb")])
def test_invalid_mass_or_unit_rejected(mass, unit):
    with pytest.raises(StoichiometryInputError):
        calculate_mass_to_mass_stoichiometry("CaCO3 -> CaO + CO2", "CaCO3", mass, unit)


def test_api_mass_to_mass_endpoint():
    response = client.post("/api/v1/calculators/mass-to-mass", json={
        "equation": "CaCO3 -> CaO + CO2",
        "basis_reactant": "CaCO3",
        "input_mass": 10,
        "input_mass_unit": "g",
    })
    assert response.status_code == 200
    data = response.json()
    assert data["basis_reactant"] == "CaCO3"
    assert data["products"][0]["mass_g"] == pytest.approx(5.603, rel=2e-3)


def test_api_rejects_product_as_basis_reactant():
    response = client.post("/api/v1/calculators/mass-to-mass", json={
        "equation": "CaCO3 -> CaO + CO2",
        "basis_reactant": "CO2",
        "input_mass": 10,
        "input_mass_unit": "g",
    })
    assert response.status_code == 422


def test_api_rejects_extra_fields():
    response = client.post("/api/v1/calculators/mass-to-mass", json={
        "equation": "CaCO3 -> CaO + CO2",
        "basis_reactant": "CaCO3",
        "input_mass": 10,
        "input_mass_unit": "g",
        "unexpected": "not allowed",
    })
    assert response.status_code == 422
