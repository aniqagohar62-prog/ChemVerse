"""Unit tests for the four-variable dilution calculator."""
import pytest
from src.modules.chemistry_calculators.dilution_calculator import DilutionInputError, calculate_dilution


def test_solve_final_concentration():
    r = calculate_dilution("c2", 1.0, 10.0, None, 100.0, "M", "mL")
    assert r.solved_value == pytest.approx(0.1)
    assert r.dilution_factor == pytest.approx(10)
    assert r.solvent_volume_l == pytest.approx(0.09)


def test_solve_final_volume():
    r = calculate_dilution("v2", 2.0, 5.0, 0.5, None, "M", "mL")
    assert r.solved_value == pytest.approx(20.0)


def test_solve_initial_volume():
    r = calculate_dilution("v1", 1.0, None, 0.2, 50.0, "M", "mL")
    assert r.solved_value == pytest.approx(10.0)


def test_solve_initial_concentration():
    r = calculate_dilution("c1", None, 10.0, 0.1, 100.0, "M", "mL")
    assert r.solved_value == pytest.approx(1.0)


def test_concentration_and_volume_unit_conversion():
    r = calculate_dilution("c2", 1000, 10, None, 100, "mM", "uL")
    assert r.solved_value == pytest.approx(100)
    assert r.c1_mol_l == pytest.approx(1.0)
    assert r.v2_l == pytest.approx(1e-4)


def test_equal_concentrations_and_volumes_are_allowed():
    r = calculate_dilution("c2", 1, 20, None, 20, "M", "mL")
    assert r.solved_value == pytest.approx(1)
    assert r.dilution_factor == pytest.approx(1)
    assert r.solvent_volume_l == pytest.approx(0)


def test_steps_and_assumptions_are_returned():
    r = calculate_dilution("c2", 1, 10, None, 100, "M", "mL")
    assert len(r.calculation_steps) == 6
    assert len(r.notes) >= 2


@pytest.mark.parametrize("args", [
    ("c2", 1, 10, None, None, "M", "mL"),
    ("c2", 1, 10, 0.1, 100, "M", "mL"),
    ("c1", None, None, 0.1, 100, "M", "mL"),
    ("unknown", 1, 10, None, 100, "M", "mL"),
    ("c2", 1, 10, None, 100, "bad", "mL"),
    ("c2", 1, 10, None, 100, "M", "bad"),
])
def test_invalid_selection_or_units(args):
    with pytest.raises(DilutionInputError):
        calculate_dilution(*args)


@pytest.mark.parametrize("value", [0, -1, float("nan"), float("inf")])
def test_nonpositive_or_nonfinite_known_values_are_rejected(value):
    with pytest.raises(DilutionInputError):
        calculate_dilution("c2", 1, 10, None, value, "M", "mL")


def test_final_concentration_cannot_exceed_initial_concentration():
    with pytest.raises(DilutionInputError, match="initial concentration"):
        calculate_dilution("c1", None, 100, 0.1, 10, "M", "mL")


def test_final_volume_cannot_be_smaller_than_aliquot_volume():
    with pytest.raises(DilutionInputError, match="initial concentration"):
        calculate_dilution("c2", 1, 20, None, 10, "M", "mL")


def test_overflow_result_is_rejected():
    with pytest.raises(DilutionInputError):
        calculate_dilution("c1", None, 1e-308, 1e308, 1e308, "M", "L")


def test_unit_conversion_underflow_is_rejected():
    with pytest.raises(DilutionInputError, match="unit conversion"):
        calculate_dilution("c2", 5e-324, 1, None, 1, "nM", "L")
