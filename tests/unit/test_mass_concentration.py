"""Unit tests for mass-concentration calculations."""
import math

import pytest

from src.modules.chemistry_calculators.mass_concentration import (
    MassConcentrationInputError,
    calculate_mass_concentration,
)


def calc(mass, mass_unit, volume, volume_unit):
    return calculate_mass_concentration(
        solute_mass=mass, solute_mass_unit=mass_unit,
        solution_volume=volume, solution_volume_unit=volume_unit,
    )


def test_one_gram_per_litre_returns_equivalent_units():
    result = calc(1, "g", 1, "L")
    assert result.concentration_g_l == pytest.approx(1)
    assert result.concentration_mg_l == pytest.approx(1000)
    assert result.concentration_ug_l == pytest.approx(1_000_000)
    assert result.concentration_kg_m3 == pytest.approx(1)
    assert result.concentration_mg_ml == pytest.approx(1)
    assert result.concentration_ug_ml == pytest.approx(1000)
    assert result.concentration_g_ml == pytest.approx(0.001)


def test_milligram_per_millilitre_known_example():
    result = calc(5, "mg", 2, "mL")
    assert result.concentration_mg_ml == pytest.approx(2.5)
    assert result.concentration_g_l == pytest.approx(2.5)


def test_microgram_per_litre_known_example():
    result = calc(5, "ug", 2, "L")
    assert result.concentration_ug_l == pytest.approx(2.5)
    assert result.concentration_mg_l == pytest.approx(0.0025)


def test_nanogram_per_microlitre_conversion():
    result = calc(10, "ng", 2, "uL")
    assert result.concentration_mg_l == pytest.approx(5)


def test_kilogram_per_litre_conversion():
    result = calc(1, "kg", 1, "L")
    assert result.concentration_g_l == pytest.approx(1000)


@pytest.mark.parametrize("mass_unit,volume_unit", [
    ("ng", "uL"), ("ug", "mL"), ("mg", "L"),
    ("g", "uL"), ("kg", "mL"),
])
def test_supported_unit_combinations_are_consistent(mass_unit, volume_unit):
    result = calc(1, mass_unit, 1, volume_unit)
    assert result.concentration_g_l > 0
    assert result.concentration_mg_l == pytest.approx(result.concentration_g_l * 1000)
    assert result.concentration_ug_l == pytest.approx(result.concentration_g_l * 1e6)


@pytest.mark.parametrize("mass,unit,volume,vunit", [
    (0, "mg", 1, "L"), (-1, "mg", 1, "L"),
    (1, "mg", 0, "L"), (1, "mg", -1, "L"),
    (float("nan"), "mg", 1, "L"), (1, "mg", float("inf"), "L"),
    (True, "mg", 1, "L"), (1, "mg", False, "L"),
    (1, "bad", 1, "L"), (1, "mg", 1, "bad"),
])
def test_invalid_inputs_raise(mass, unit, volume, vunit):
    with pytest.raises(MassConcentrationInputError):
        calc(mass, unit, volume, vunit)


def test_underflow_after_mass_conversion_is_rejected():
    with pytest.raises(MassConcentrationInputError):
        calc(1e-320, "ng", 1, "L")


def test_overflow_in_calculated_result_is_rejected():
    with pytest.raises(MassConcentrationInputError):
        calc(1e308, "kg", 1e-308, "L")


def test_steps_and_scientific_notes_are_returned():
    result = calc(5, "mg", 2, "L")
    assert len(result.calculation_steps) >= 3
    assert any("density" in note.lower() for note in result.notes)
    assert any("final total solution volume" in note.lower() for note in result.notes)
