"""Unit tests for solution preparation calculations."""
import pytest

from src.modules.chemistry_calculators.solution_preparation import (
    calculate_solution_preparation,
)
from src.modules.chemistry_calculators.molecular_weight import FormulaParseError


def solid(**overrides):
    values = dict(
        mode="solid", target_concentration=0.1, target_concentration_unit="M",
        final_volume=1, final_volume_unit="L", formula="NaCl",
    )
    values.update(overrides)
    return calculate_solution_preparation(**values)


def dilution(**overrides):
    values = dict(
        mode="dilution", target_concentration=0.1, target_concentration_unit="M",
        final_volume=100, final_volume_unit="mL",
        stock_concentration=1, stock_concentration_unit="M",
    )
    values.update(overrides)
    return calculate_solution_preparation(**values)


def test_solid_preparation_known_nacl_example():
    result = solid()
    assert result.required_amount_mol == pytest.approx(0.1)
    assert result.molar_mass_g_mol == pytest.approx(58.443, abs=0.002)
    assert result.required_mass_g == pytest.approx(5.8443, abs=0.001)
    assert result.stock_aliquot_l is None


def test_solid_preparation_millimolar_volume_conversion():
    result = solid(target_concentration=100, target_concentration_unit="mM", final_volume=250, final_volume_unit="mL")
    assert result.required_amount_mol == pytest.approx(0.025)
    assert result.required_mass_g == pytest.approx(1.461075, abs=0.001)


def test_solid_preparation_micromolar():
    result = solid(target_concentration=250, target_concentration_unit="uM", final_volume=500, final_volume_unit="mL")
    assert result.required_amount_mol == pytest.approx(0.000125)
    assert result.required_mass_g == pytest.approx(0.007305, abs=0.00001)


def test_stock_dilution_known_example():
    result = dilution()
    assert result.stock_aliquot_ml == pytest.approx(10)
    assert result.estimated_diluent_volume_l == pytest.approx(0.09)
    assert result.required_amount_mol == pytest.approx(0.01)


def test_stock_dilution_with_mixed_concentration_units():
    result = dilution(
        stock_concentration=500, stock_concentration_unit="mM",
        target_concentration=50, target_concentration_unit="mM",
        final_volume=250, final_volume_unit="mL",
    )
    assert result.stock_aliquot_ml == pytest.approx(25)
    assert result.estimated_diluent_volume_l == pytest.approx(0.225)


def test_equal_stock_and_target_uses_entire_final_volume():
    result = dilution(target_concentration=1, stock_concentration=1)
    assert result.stock_aliquot_ml == pytest.approx(100)
    assert result.estimated_diluent_volume_l == pytest.approx(0)


@pytest.mark.parametrize("kwargs", [
    {"target_concentration": 0}, {"target_concentration": -1},
    {"final_volume": 0}, {"final_volume": -1},
    {"target_concentration_unit": "bad"}, {"final_volume_unit": "mLitre"},
    {"mode": "bad"}, {"formula": ""},
])
def test_invalid_solid_inputs_raise(kwargs):
    with pytest.raises(FormulaParseError):
        solid(**kwargs)


def test_solid_requires_formula():
    with pytest.raises(FormulaParseError):
        solid(formula=None)


def test_dilution_requires_stock_inputs():
    with pytest.raises(FormulaParseError):
        dilution(stock_concentration=None)


def test_stock_cannot_be_less_concentrated_than_target():
    with pytest.raises(FormulaParseError):
        dilution(stock_concentration=0.05, target_concentration=0.1)


def test_dilution_rejects_formula():
    with pytest.raises(FormulaParseError):
        dilution(formula="NaCl")


def test_solid_rejects_stock_fields():
    with pytest.raises(FormulaParseError):
        solid(stock_concentration=1, stock_concentration_unit="M")


def test_nonfinite_and_boolean_inputs_raise():
    for bad in (True, float("nan"), float("inf"), float("-inf")):
        with pytest.raises(FormulaParseError):
            solid(target_concentration=bad)


def test_steps_and_notes_are_included():
    result = solid()
    assert len(result.calculation_steps) >= 5
    assert any("final total solution volume" in note.lower() for note in result.notes)
