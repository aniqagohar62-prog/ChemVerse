"""Unit tests for pH and pOH calculations."""
import math

import pytest

from src.modules.chemistry_calculators.acid_base_calculator import (
    AcidBaseInputError, calculate_ph, calculate_poh,
)


@pytest.mark.parametrize("value,unit,expected", [
    (1e-3, "M", 3.0),
    (1, "mM", 3.0),
    (1000, "uM", 3.0),
    (1e6, "nM", 3.0),
    (1e-7, "M", 7.0),
    (1, "M", 0.0),
    (10, "M", -1.0),
])
def test_ph_known_values_and_units(value, unit, expected):
    assert calculate_ph(hydrogen_ion_concentration=value, unit=unit).calculated_value == pytest.approx(expected)


@pytest.mark.parametrize("value,unit,expected", [
    (1e-3, "M", 3.0),
    (1, "mM", 3.0),
    (1000, "uM", 3.0),
    (1e6, "nM", 3.0),
    (1e-7, "M", 7.0),
    (1, "M", 0.0),
    (10, "M", -1.0),
])
def test_poh_known_values_and_units(value, unit, expected):
    assert calculate_poh(hydroxide_ion_concentration=value, unit=unit).calculated_value == pytest.approx(expected)


@pytest.mark.parametrize("bad", [0, -1, True, float("nan"), float("inf"), float("-inf"), "1e-3"])
def test_ph_rejects_invalid_concentrations(bad):
    with pytest.raises(AcidBaseInputError):
        calculate_ph(hydrogen_ion_concentration=bad)


@pytest.mark.parametrize("bad", [0, -1, True, float("nan"), float("inf"), float("-inf"), "1e-3"])
def test_poh_rejects_invalid_concentrations(bad):
    with pytest.raises(AcidBaseInputError):
        calculate_poh(hydroxide_ion_concentration=bad)


@pytest.mark.parametrize("fn,kwargs", [
    (calculate_ph, {"hydrogen_ion_concentration": 1e-3, "unit": "bad"}),
    (calculate_poh, {"hydroxide_ion_concentration": 1e-3, "unit": "bad"}),
])
def test_rejects_unsupported_units(fn, kwargs):
    with pytest.raises(AcidBaseInputError):
        fn(**kwargs)


def test_result_contains_steps_and_scientific_limitations():
    result = calculate_ph(hydrogen_ion_concentration=1e-3)
    assert len(result.calculation_steps) == 3
    assert any("activity" in note.lower() for note in result.notes)
    assert any("temperature" in note.lower() for note in result.notes)


def test_extremely_small_positive_concentration_conversion_underflow_is_rejected():
    with pytest.raises(AcidBaseInputError):
        calculate_ph(hydrogen_ion_concentration=5e-324, unit="nM")
