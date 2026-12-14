"""Unit tests for deriving ion concentrations from pH and pOH."""
import pytest

from src.modules.chemistry_calculators.acid_base_calculator import (
    AcidBaseInputError, calculate_hydrogen_ion_concentration,
    calculate_hydroxide_ion_concentration,
)


@pytest.mark.parametrize("value,expected", [(0, 1), (1, .1), (3, 1e-3), (7, 1e-7), (14, 1e-14), (-1, 10)])
def test_hydrogen_ion_concentration_known_values(value, expected):
    result = calculate_hydrogen_ion_concentration(ph=value)
    assert result.concentration_mol_l == pytest.approx(expected)
    assert result.concentration_mmol_l == pytest.approx(expected * 1e3)
    assert result.concentration_umol_l == pytest.approx(expected * 1e6)
    assert result.concentration_nmol_l == pytest.approx(expected * 1e9)


@pytest.mark.parametrize("value,expected", [(0, 1), (1, .1), (3, 1e-3), (7, 1e-7), (14, 1e-14), (-1, 10)])
def test_hydroxide_ion_concentration_known_values(value, expected):
    result = calculate_hydroxide_ion_concentration(poh=value)
    assert result.concentration_mol_l == pytest.approx(expected)


@pytest.mark.parametrize("bad", [True, False, "7", float("nan"), float("inf"), float("-inf")])
def test_hydrogen_ion_rejects_non_numeric_or_non_finite_ph(bad):
    with pytest.raises(AcidBaseInputError):
        calculate_hydrogen_ion_concentration(ph=bad)


@pytest.mark.parametrize("bad", [True, False, "7", float("nan"), float("inf"), float("-inf")])
def test_hydroxide_ion_rejects_non_numeric_or_non_finite_poh(bad):
    with pytest.raises(AcidBaseInputError):
        calculate_hydroxide_ion_concentration(poh=bad)


@pytest.mark.parametrize("fn,kwargs", [
    (calculate_hydrogen_ion_concentration, {"ph": 10000}),
    (calculate_hydrogen_ion_concentration, {"ph": -10000}),
    (calculate_hydroxide_ion_concentration, {"poh": 10000}),
    (calculate_hydroxide_ion_concentration, {"poh": -10000}),
])
def test_rejects_concentration_outside_float_range(fn, kwargs):
    with pytest.raises(AcidBaseInputError):
        fn(**kwargs)


def test_results_include_activity_coefficient_limitation_and_steps():
    result = calculate_hydrogen_ion_concentration(ph=7)
    assert len(result.calculation_steps) == 4
    assert any("activity coefficient" in note.lower() for note in result.notes)
