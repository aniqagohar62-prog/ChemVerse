import pytest
from fastapi.testclient import TestClient

from src.backend.api.main import app
from src.modules.chemistry_calculators.stoichiometry_reagents import (
    ReactantAmount, StoichiometryInputError, calculate_excess_reagent,
    calculate_limiting_reagent,
)

client = TestClient(app)


def amounts_hydrogen():
    return [ReactantAmount("H2", 4, "mol"), ReactantAmount("O2", 1, "mol")]


def test_limiting_reagent_hydrogen_oxygen():
    result = calculate_limiting_reagent("2H2 + O2 -> 2H2O", amounts_hydrogen())
    assert result.limiting_reagents == ("O2",)
    assert result.reaction_extent_mol == pytest.approx(1)
    assert result.products[0].theoretical_amount_mol == pytest.approx(2)
    assert result.reactants[0].remaining_mol == pytest.approx(2)
    assert result.reactants[1].remaining_mol == pytest.approx(0)


def test_excess_reagent_remaining_mass():
    result = calculate_excess_reagent("2H2 + O2 -> 2H2O", amounts_hydrogen())
    hydrogen = result.reactants[0]
    assert hydrogen.is_excess
    assert hydrogen.remaining_mol == pytest.approx(2)
    assert hydrogen.remaining_mass_g == pytest.approx(2 * 2.016, rel=1e-3)
    assert not result.reactants[1].is_excess


def test_mass_inputs_convert_to_moles():
    result = calculate_limiting_reagent("2H2 + O2 -> 2H2O", [
        ReactantAmount("H2", 8.064, "g"), ReactantAmount("O2", 32, "g")
    ])
    assert result.limiting_reagents == ("O2",)
    assert result.products[0].theoretical_amount_mol == pytest.approx(2, rel=1e-4)


def test_balanced_equation_is_required():
    with pytest.raises(StoichiometryInputError, match="not balanced"):
        calculate_limiting_reagent("H2 + O2 -> H2O", amounts_hydrogen())


def test_missing_reactant_amount_is_rejected():
    with pytest.raises(StoichiometryInputError, match="exactly one amount"):
        calculate_limiting_reagent("2H2 + O2 -> 2H2O", [ReactantAmount("H2", 2, "mol")])


def test_wrong_formula_is_rejected():
    with pytest.raises(StoichiometryInputError, match="match every reactant"):
        calculate_limiting_reagent("2H2 + O2 -> 2H2O", [
            ReactantAmount("H2", 2, "mol"), ReactantAmount("N2", 1, "mol")
        ])


def test_duplicate_species_rejected():
    with pytest.raises(StoichiometryInputError, match="more than once"):
        calculate_limiting_reagent("H2 + H2 + O2 -> 2H2O", amounts_hydrogen())


def test_equal_stoichiometric_ratios_are_co_limiting():
    result = calculate_limiting_reagent("2H2 + O2 -> 2H2O", [
        ReactantAmount("H2", 2, "mol"), ReactantAmount("O2", 1, "mol")
    ])
    assert set(result.limiting_reagents) == {"H2", "O2"}


def test_unit_conversion_mmol():
    result = calculate_limiting_reagent("2H2 + O2 -> 2H2O", [
        ReactantAmount("H2", 4000, "mmol"), ReactantAmount("O2", 1000, "mmol")
    ])
    assert result.products[0].theoretical_amount_mol == pytest.approx(2)


def test_invalid_unit_rejected():
    with pytest.raises(StoichiometryInputError, match="units must be"):
        calculate_limiting_reagent("2H2 + O2 -> 2H2O", [
            ReactantAmount("H2", 4, "L"), ReactantAmount("O2", 1, "mol")
        ])


@pytest.mark.parametrize("equation", ["", "H2 + O2", "H2 + O2 -> H2O + H2O", "2H2 + O2 -> 2H2O -> H2O"])
def test_invalid_equation_rejected(equation):
    with pytest.raises(StoichiometryInputError):
        calculate_limiting_reagent(equation, amounts_hydrogen())


def test_api_limiting_and_excess_routes():
    payload = {"equation": "2H2 + O2 -> 2H2O", "reactant_amounts": [
        {"formula": "H2", "quantity": 4, "unit": "mol"},
        {"formula": "O2", "quantity": 1, "unit": "mol"}
    ]}
    limiting = client.post("/api/v1/calculators/limiting-reagent", json=payload)
    excess = client.post("/api/v1/calculators/excess-reagent", json=payload)
    assert limiting.status_code == 200
    assert limiting.json()["limiting_reagents"] == ["O2"]
    assert excess.status_code == 200
    assert excess.json()["reactants"][0]["remaining_mol"] == pytest.approx(2)


def test_api_rejects_unbalanced_equation():
    response = client.post("/api/v1/calculators/limiting-reagent", json={
        "equation": "H2 + O2 -> H2O",
        "reactant_amounts": [{"formula":"H2","quantity":2,"unit":"mol"},{"formula":"O2","quantity":1,"unit":"mol"}]
    })
    assert response.status_code == 422


def test_api_rejects_extra_fields():
    response = client.post("/api/v1/calculators/excess-reagent", json={
        "equation": "2H2 + O2 -> 2H2O",
        "reactant_amounts": [{"formula":"H2","quantity":2,"unit":"mol"},{"formula":"O2","quantity":1,"unit":"mol"}],
        "unexpected": True
    })
    assert response.status_code == 422
