"""Unit tests for molality calculations."""
import pytest

from src.modules.chemistry_calculators.molality_calculator import (
    MolalityInputError,
    calculate_molality,
)
from src.modules.chemistry_calculators.molecular_weight import FormulaParseError


def test_amount_based_molality():
    result = calculate_molality("amount", 0.1, "mol", 0.5, "kg")
    assert result.molality_mol_kg == pytest.approx(0.2)
    assert result.molality_mmol_kg == pytest.approx(200)
    assert result.amount_mol == pytest.approx(0.1)


def test_amount_and_solvent_mass_unit_conversions():
    result = calculate_molality("amount", 100, "mmol", 250, "g")
    assert result.molality_mol_kg == pytest.approx(0.4)


def test_micromole_and_milligram_solvent():
    result = calculate_molality("amount", 500, "umol", 100000, "mg")
    assert result.molality_mol_kg == pytest.approx(0.005)


def test_mass_based_molality_uses_formula_molar_mass():
    result = calculate_molality("mass", 5.844, "g", 0.5, "kg", "NaCl")
    assert result.molality_mol_kg == pytest.approx(0.2, rel=2e-4)
    assert result.molar_mass_g_mol == pytest.approx(58.44, abs=0.02)
    assert result.formula == "NaCl"


def test_mass_milligrams_and_grams_of_solvent():
    result = calculate_molality("mass", 5844, "mg", 500, "g", "NaCl")
    assert result.molality_mol_kg == pytest.approx(0.2, rel=3e-4)


def test_steps_source_and_scientific_notes_are_returned():
    result = calculate_molality("amount", 1, "mol", 1, "kg")
    assert len(result.calculation_steps) == 3
    assert result.source
    assert any("solvent alone" in note for note in result.notes)


@pytest.mark.parametrize("value", [0, -1, float("nan"), float("inf")])
def test_nonpositive_or_nonfinite_amount_and_solvent_mass_rejected(value):
    with pytest.raises(MolalityInputError):
        calculate_molality("amount", value, "mol", 1, "kg")
    with pytest.raises(MolalityInputError):
        calculate_molality("amount", 1, "mol", value, "kg")


@pytest.mark.parametrize("args", [
    ("amount", 1, "g", 1, "kg", None),
    ("mass", 1, "mol", 1, "kg", "H2O"),
    ("mass", 1, "g", 1, "kg", None),
    ("amount", 1, "mol", 1, "kgx", None),
    ("other", 1, "mol", 1, "kg", None),
    ("amount", 1, "mol", 1, "kg", "H2O"),
])
def test_invalid_basis_units_and_formula_combinations_rejected(args):
    with pytest.raises(FormulaParseError):
        calculate_molality(*args)


def test_invalid_chemical_formula_rejected():
    with pytest.raises(FormulaParseError):
        calculate_molality("mass", 1, "g", 1, "kg", "Xx2")


def test_solvent_mass_is_not_solution_mass():
    result = calculate_molality("amount", 0.5, "mol", 500, "g")
    assert result.molality_mol_kg == pytest.approx(1.0)
