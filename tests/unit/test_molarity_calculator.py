"""Unit tests for molarity calculations."""
import pytest

from src.modules.chemistry_calculators.molarity_calculator import calculate_molarity
from src.modules.chemistry_calculators.molecular_weight import FormulaParseError


def test_amount_based_molarity_mol_and_litre():
    result = calculate_molarity("amount", 0.1, "mol", 0.5, "L")
    assert result.concentration_mol_l == pytest.approx(0.2)
    assert result.concentration_mmol_l == pytest.approx(200)
    assert result.amount_mol == pytest.approx(0.1)


def test_amount_and_volume_unit_conversions():
    result = calculate_molarity("amount", 100, "mmol", 250, "mL")
    assert result.concentration_mol_l == pytest.approx(0.4)


def test_micromole_input():
    result = calculate_molarity("amount", 500, "umol", 100, "mL")
    assert result.concentration_mol_l == pytest.approx(0.005)


def test_mass_based_molarity_uses_formula_molar_mass():
    result = calculate_molarity("mass", 5.844, "g", 0.5, "L", "NaCl")
    assert result.concentration_mol_l == pytest.approx(0.2, rel=2e-4)
    assert result.molar_mass_g_mol == pytest.approx(58.44, abs=0.02)
    assert result.formula == "NaCl"


def test_mass_milligrams_and_millilitres():
    result = calculate_molarity("mass", 5844, "mg", 500, "mL", "NaCl")
    assert result.concentration_mol_l == pytest.approx(0.2, rel=3e-4)


def test_result_includes_steps_source_and_notes():
    result = calculate_molarity("amount", 1, "mol", 1, "L")
    assert len(result.calculation_steps) == 3
    assert result.source
    assert result.notes


@pytest.mark.parametrize("value", [0, -1, float("nan"), float("inf")])
def test_invalid_quantity_and_volume_are_rejected(value):
    with pytest.raises(FormulaParseError):
        calculate_molarity("amount", value, "mol", 1, "L")
    with pytest.raises(FormulaParseError):
        calculate_molarity("amount", 1, "mol", value, "L")


@pytest.mark.parametrize("args", [
    ("amount", 1, "g", 1, "L", None),
    ("mass", 1, "mol", 1, "L", "H2O"),
    ("mass", 1, "g", 1, "L", None),
    ("amount", 1, "mol", 1, "mLx", None),
    ("other", 1, "mol", 1, "L", None),
    ("amount", 1, "mol", 1, "L", "H2O"),
])
def test_invalid_basis_units_or_formula_are_rejected(args):
    with pytest.raises(FormulaParseError):
        calculate_molarity(*args)


def test_invalid_chemical_formula_is_rejected():
    with pytest.raises(FormulaParseError):
        calculate_molarity("mass", 1, "g", 1, "L", "Xx2")
