import math
import pytest

from src.modules.chemistry_calculators.normality_calculator import (
    NormalityInputError, calculate_normality,
)
from src.modules.chemistry_calculators.molecular_weight import FormulaParseError


def test_amount_based_normality_known_example():
    result = calculate_normality("amount", 0.1, "mol", 2, 1, "L")
    assert result.molarity_mol_l == pytest.approx(0.1)
    assert result.normality_eq_l == pytest.approx(0.2)
    assert result.normality_meq_l == pytest.approx(200)


def test_mass_based_normality_known_example():
    result = calculate_normality("mass", 4.9, "g", 2, 1, "L", "H2SO4")
    assert result.amount_mol == pytest.approx(0.05, rel=2e-3)
    assert result.normality_eq_l == pytest.approx(0.1, rel=2e-3)
    assert result.formula == "H2SO4"


def test_unit_conversions_and_fractional_n_factor():
    result = calculate_normality("amount", 100, "mmol", 0.5, 500, "mL")
    assert result.molarity_mol_l == pytest.approx(0.2)
    assert result.normality_eq_l == pytest.approx(0.1)


@pytest.mark.parametrize("kwargs", [
    {"basis": "amount", "quantity": 1, "unit": "g", "n_factor": 1, "volume": 1, "volume_unit": "L"},
    {"basis": "mass", "quantity": 1, "unit": "g", "n_factor": 1, "volume": 1, "volume_unit": "L"},
    {"basis": "amount", "quantity": 1, "unit": "mol", "n_factor": 0, "volume": 1, "volume_unit": "L"},
    {"basis": "amount", "quantity": 1, "unit": "mol", "n_factor": 1, "volume": 1, "volume_unit": "mLx"},
    {"basis": "other", "quantity": 1, "unit": "mol", "n_factor": 1, "volume": 1, "volume_unit": "L"},
])
def test_invalid_inputs(kwargs):
    with pytest.raises(NormalityInputError):
        calculate_normality(**kwargs)


@pytest.mark.parametrize("quantity,n_factor,volume", [
    (0, 1, 1), (-1, 1, 1), (1, -1, 1), (1, 1, 0),
    (math.inf, 1, 1), (1, math.nan, 1), (1, 1, math.inf),
    (True, 1, 1),
])
def test_nonpositive_nonfinite_and_boolean_inputs_rejected(quantity, n_factor, volume):
    with pytest.raises(NormalityInputError):
        calculate_normality("amount", quantity, "mol", n_factor, volume, "L")


def test_amount_path_rejects_formula():
    with pytest.raises(NormalityInputError, match="Do not enter"):
        calculate_normality("amount", 1, "mol", 1, 1, "L", formula="NaCl")


def test_mass_path_requires_valid_formula():
    with pytest.raises(NormalityInputError, match="formula"):
        calculate_normality("mass", 1, "g", 1, 1, "L")
    with pytest.raises(FormulaParseError):
        calculate_normality("mass", 1, "g", 1, 1, "L", "BadFormula")
