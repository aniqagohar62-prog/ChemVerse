import pytest
from fastapi.testclient import TestClient
from src.backend.api.main import app
from src.modules.chemistry_calculators.stoichiometry_reagents import ReactantAmount, StoichiometryInputError
from src.modules.chemistry_calculators.stoichiometry_yield import calculate_theoretical_yield, calculate_percentage_yield
from src.modules.chemistry_calculators.equation_balancing import balance_chemical_equation

client = TestClient(app)


def h2_o2():
    return [ReactantAmount("H2", 4, "mol"), ReactantAmount("O2", 1, "mol")]


def test_theoretical_yield_water():
    result = calculate_theoretical_yield("2H2 + O2 -> 2H2O", h2_o2(), "H2O")
    assert result.theoretical_amount_mol == pytest.approx(2)
    assert result.theoretical_mass_g == pytest.approx(36.03, rel=2e-3)
    assert result.limiting_reagents == ("O2",)


def test_theoretical_yield_selects_product_from_equation():
    with pytest.raises(StoichiometryInputError, match="product side"):
        calculate_theoretical_yield("2H2 + O2 -> 2H2O", h2_o2(), "H2")


def test_percentage_yield_from_mass():
    result = calculate_percentage_yield("2H2 + O2 -> 2H2O", h2_o2(), "H2O", 30.0, "g")
    assert result.percentage_yield == pytest.approx(30 / 36.03 * 100, rel=2e-3)
    assert result.actual_amount_mol == pytest.approx(30 / 18.015, rel=2e-3)


def test_percentage_yield_from_moles_and_above_100_is_not_clipped():
    result = calculate_percentage_yield("2H2 + O2 -> 2H2O", h2_o2(), "H2O", 2.1, "mol")
    assert result.percentage_yield == pytest.approx(105)
    assert result.percentage_yield > 100


@pytest.mark.parametrize("quantity,unit", [(0,"g"),(-1,"g"),(float("inf"),"g"),(1,"L")])
def test_percentage_yield_invalid_actual_values(quantity, unit):
    with pytest.raises(StoichiometryInputError):
        calculate_percentage_yield("2H2 + O2 -> 2H2O", h2_o2(), "H2O", quantity, unit)


@pytest.mark.parametrize("equation,expected", [
    ("H2 + O2 -> H2O", "2 H2 + O2 -> 2 H2O"),
    ("Fe + O2 -> Fe2O3", "4 Fe + 3 O2 -> 2 Fe2O3"),
    ("C2H6 + O2 -> CO2 + H2O", "2 C2H6 + 7 O2 -> 4 CO2 + 6 H2O"),
    ("Al + HCl -> AlCl3 + H2", "2 Al + 6 HCl -> 2 AlCl3 + 3 H2"),
    ("NaOH + H2SO4 -> Na2SO4 + H2O", "2 NaOH + H2SO4 -> Na2SO4 + 2 H2O"),
])
def test_equation_balancing_known_examples(equation, expected):
    result = balance_chemical_equation(equation)
    assert result["balanced_equation"] == expected
    assert all(x["reactants"] == x["products"] for x in result["atom_counts"].values())


def test_balance_with_hydrate_formula():
    result = balance_chemical_equation("CuSO4.5H2O -> CuSO4 + H2O")
    assert result["balanced_equation"] == "CuSO4.5H2O -> CuSO4 + 5 H2O"


def test_equation_balancing_ambiguous_rejected():
    with pytest.raises(StoichiometryInputError):
        balance_chemical_equation("H2 + O2 -> H2O + H2O2")


def test_equation_balancing_impossible_species_rejected():
    with pytest.raises(StoichiometryInputError):
        balance_chemical_equation("H2 -> O2")


def test_equation_balancing_invalid_syntax_rejected():
    with pytest.raises(StoichiometryInputError):
        balance_chemical_equation("H2 + -> H2O")


def test_yield_api_routes():
    payload = {"equation":"2H2 + O2 -> 2H2O","reactant_amounts":[{"formula":"H2","quantity":4,"unit":"mol"},{"formula":"O2","quantity":1,"unit":"mol"}],"product_formula":"H2O"}
    theoretical = client.post("/api/v1/calculators/theoretical-yield", json=payload)
    assert theoretical.status_code == 200
    assert theoretical.json()["theoretical_amount_mol"] == pytest.approx(2)
    actual = dict(payload, actual_quantity=30, actual_unit="g")
    percentage = client.post("/api/v1/calculators/percentage-yield", json=actual)
    assert percentage.status_code == 200
    assert percentage.json()["percentage_yield"] == pytest.approx(83.26, rel=2e-3)


def test_balance_api_route():
    response = client.post("/api/v1/calculators/balance-equation", json={"equation":"H2 + O2 -> H2O"})
    assert response.status_code == 200
    assert response.json()["balanced_equation"] == "2 H2 + O2 -> 2 H2O"


def test_yield_api_validation_and_extra_fields():
    payload = {"equation":"2H2 + O2 -> 2H2O","reactant_amounts":[{"formula":"H2","quantity":4,"unit":"mol"},{"formula":"O2","quantity":1,"unit":"mol"}],"product_formula":"H2O","actual_quantity":1,"actual_unit":"L","extra":True}
    response = client.post("/api/v1/calculators/percentage-yield", json=payload)
    assert response.status_code == 422
