"""Unit tests for mole, mass, and particle conversions."""
import math

import pytest

from src.modules.chemistry_calculators.mole_calculator import (
    AVOGADRO_CONSTANT,
    calculate_mole_conversion,
)
from src.modules.chemistry_calculators.molecular_weight import FormulaParseError


def test_mass_to_moles_for_one_mole_of_water():
    result = calculate_mole_conversion("mass_to_moles", 18.015, "g", "H2O")
    assert result.result_quantity == pytest.approx(1.0, rel=1e-6)
    assert result.result_unit == "mol"
    assert result.molar_mass_g_mol == pytest.approx(18.015, abs=0.002)
    assert result.formula == "H2O"


def test_moles_to_mass_for_water():
    result = calculate_mole_conversion("moles_to_mass", 1, "mol", "H2O")
    assert result.result_quantity == pytest.approx(18.015, abs=0.002)
    assert result.result_unit == "g"


def test_mass_input_milligrams_is_converted_to_grams():
    result = calculate_mole_conversion("mass_to_moles", 1000, "mg", "H2O")
    assert result.result_quantity == pytest.approx(1 / 18.015, rel=1e-6)


def test_mass_input_kilograms_is_converted_to_grams():
    result = calculate_mole_conversion("mass_to_moles", 1, "kg", "H2O")
    assert result.result_quantity == pytest.approx(1000 / 18.015, rel=1e-6)


def test_moles_input_millimoles_is_converted():
    result = calculate_mole_conversion("moles_to_mass", 1, "mmol", "H2O")
    assert result.result_quantity == pytest.approx(0.018015, abs=2e-6)


def test_moles_input_micromoles_is_converted():
    result = calculate_mole_conversion("moles_to_mass", 1, "umol", "H2O")
    assert result.result_quantity == pytest.approx(0.000018015, abs=2e-9)


def test_particles_to_moles_using_exact_avogadro_constant():
    result = calculate_mole_conversion(
        "particles_to_moles", AVOGADRO_CONSTANT, "particles"
    )
    assert result.result_quantity == pytest.approx(1.0)
    assert result.result_unit == "mol"
    assert result.molar_mass_g_mol is None


def test_moles_to_particles_using_exact_avogadro_constant():
    result = calculate_mole_conversion("moles_to_particles", 1, "mol")
    assert result.result_quantity == pytest.approx(AVOGADRO_CONSTANT)
    assert result.result_unit == "particles"


def test_half_mole_particle_count():
    result = calculate_mole_conversion("moles_to_particles", 0.5, "mol")
    assert result.result_quantity == pytest.approx(3.01107038e23, rel=1e-9)


def test_result_contains_steps_and_source():
    result = calculate_mole_conversion("mass_to_moles", 18.015, "g", "H2O")
    assert len(result.calculation_steps) >= 3
    assert "molecular-weight engine" in result.constant_source


@pytest.mark.parametrize("quantity", [0, -1, float("nan"), float("inf"), -float("inf")])
def test_non_positive_or_non_finite_quantity_is_rejected(quantity):
    with pytest.raises(FormulaParseError):
        calculate_mole_conversion("mass_to_moles", quantity, "g", "H2O")


@pytest.mark.parametrize(
    ("mode", "quantity", "unit", "formula"),
    [
        ("mass_to_moles", 1, "mol", "H2O"),
        ("moles_to_mass", 1, "g", "H2O"),
        ("particles_to_moles", 1, "mol", None),
        ("moles_to_particles", 1, "particles", None),
        ("mass_to_moles", 1, "g", None),
        ("moles_to_mass", 1, "mol", ""),
    ],
)
def test_incompatible_units_or_missing_formula_are_rejected(mode, quantity, unit, formula):
    with pytest.raises(FormulaParseError):
        calculate_mole_conversion(mode, quantity, unit, formula)


def test_invalid_formula_is_rejected():
    with pytest.raises(FormulaParseError):
        calculate_mole_conversion("mass_to_moles", 10, "g", "Xx2")


def test_fractional_particle_count_is_rejected():
    with pytest.raises(FormulaParseError, match="whole number"):
        calculate_mole_conversion("particles_to_moles", 1.5, "particles")


def test_unknown_mode_is_rejected():
    with pytest.raises(FormulaParseError):
        calculate_mole_conversion("unknown", 1, "mol")  # type: ignore[arg-type]
