import math

import pytest

from src.modules.chemistry_calculators.molecular_weight import (
    FormulaParseError,
    UnsupportedElementError,
    calculate_molecular_weight,
    parse_formula,
)


@pytest.mark.parametrize(
    ("formula", "expected"),
    [
        ("H2O", 18.015),
        ("C2H6O", 46.069),
        ("C6H12O6", 180.156),
        ("Ca(OH)2", 74.092),
        ("(NH4)2SO4", 132.141),
        ("NaCl", 58.443),
    ],
)
def test_common_formula_molar_masses(formula, expected):
    result = calculate_molecular_weight(formula)
    assert result.molar_mass_g_mol == pytest.approx(expected, abs=0.002)
    assert result.unit == "g/mol"
    assert math.isfinite(result.molar_mass_g_mol)


def test_hydrate_formula_with_middle_dot():
    result = calculate_molecular_weight("CuSO4·5H2O")
    assert result.element_counts == {"H": 10, "O": 9, "S": 1, "Cu": 1}
    assert result.molar_mass_g_mol == pytest.approx(249.685, abs=0.01)


def test_hydrate_formula_with_ascii_period():
    result = calculate_molecular_weight("CuSO4.5H2O")
    assert result.element_counts == {"H": 10, "O": 9, "S": 1, "Cu": 1}


def test_nested_parentheses():
    assert parse_formula("Al2(SO4)3") == {"Al": 2, "S": 3, "O": 12}


def test_formula_whitespace_is_ignored():
    assert parse_formula(" Ca ( OH ) 2 ") == {"Ca": 1, "O": 2, "H": 2}


@pytest.mark.parametrize(
    "formula",
    ["", "()", "H0", "H-2", "2", "2H2O", "H2O)", "(OH", "H2O..NaCl", "Xx2", "(Xx)2", "NaCl+"],
)
def test_invalid_formulas_are_rejected(formula):
    with pytest.raises(FormulaParseError):
        calculate_molecular_weight(formula)


def test_element_without_standard_atomic_weight_is_rejected():
    with pytest.raises(UnsupportedElementError):
        calculate_molecular_weight("TcO4")


def test_result_contains_auditable_calculation_steps_and_source():
    result = calculate_molecular_weight("H2O")
    assert result.calculation_steps[0].startswith("H:")
    assert result.calculation_steps[-1].startswith("Total molar mass")
    assert result.atomic_weight_source.startswith("RDKit periodic table")
    assert len(result.notes) >= 2
