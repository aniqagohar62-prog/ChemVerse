import math
import pytest

from src.modules.chemistry_calculators.percentage_concentration import (
    PercentageConcentrationInputError, calculate_percentage_concentration,
)


@pytest.mark.parametrize("kind,solute,solute_unit,solution,solution_unit,expected", [
    ("w_w", 10, "g", 100, "g", 10.0),
    ("w_w", 50, "mg", 1, "g", 5.0),
    ("w_v", 5, "g", 100, "mL", 5.0),
    ("w_v", 25, "mg", 0.5, "L", 0.005),
    ("v_v", 10, "mL", 100, "mL", 10.0),
    ("v_v", 250, "uL", 0.5, "L", 0.05),
])
def test_known_percentage_examples(kind, solute, solute_unit, solution, solution_unit, expected):
    result = calculate_percentage_concentration(kind, solute, solute_unit, solution, solution_unit)
    assert result.percentage == pytest.approx(expected)
    assert result.calculation_steps
    assert result.notes


def test_w_w_rejects_solute_mass_greater_than_solution_mass():
    with pytest.raises(PercentageConcentrationInputError, match="cannot exceed"):
        calculate_percentage_concentration("w_w", 101, "g", 100, "g")


def test_v_v_rejects_solute_volume_greater_than_solution_volume():
    with pytest.raises(PercentageConcentrationInputError, match="cannot exceed"):
        calculate_percentage_concentration("v_v", 101, "mL", 100, "mL")


@pytest.mark.parametrize("kind,solute_unit,solution_unit", [
    ("w_w", "mL", "g"), ("w_v", "g", "kg"), ("v_v", "g", "mL"),
    ("unknown", "g", "mL"),
])
def test_incompatible_or_unknown_units_rejected(kind, solute_unit, solution_unit):
    with pytest.raises(PercentageConcentrationInputError):
        calculate_percentage_concentration(kind, 1, solute_unit, 10, solution_unit)


@pytest.mark.parametrize("solute,solution", [
    (0, 1), (-1, 1), (1, 0), (1, -1),
    (math.inf, 1), (1, math.nan), (True, 1),
])
def test_nonpositive_nonfinite_and_boolean_inputs_rejected(solute, solution):
    with pytest.raises(PercentageConcentrationInputError):
        calculate_percentage_concentration("w_w", solute, "g", solution, "g")


def test_invalid_numeric_overflow_rejected():
    with pytest.raises(PercentageConcentrationInputError):
        calculate_percentage_concentration("w_w", 1e308, "kg", 1e308, "kg")
