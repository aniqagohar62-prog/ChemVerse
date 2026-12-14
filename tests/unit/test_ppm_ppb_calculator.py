import math
import pytest

from src.modules.chemistry_calculators.ppm_ppb_calculator import (
    PpmPpbInputError, calculate_ppm_ppb,
)


def test_mass_fraction_one_mg_per_kg_is_one_ppm():
    result = calculate_ppm_ppb(
        basis="mass_fraction", solute_mass=1, solute_mass_unit="mg",
        sample_quantity=1, sample_unit="kg",
    )
    assert result.ppm == pytest.approx(1)
    assert result.ppb == pytest.approx(1000)
    assert result.concentration_mg_l is None


def test_mass_fraction_one_ug_per_kg_is_one_ppb():
    result = calculate_ppm_ppb(
        basis="mass_fraction", solute_mass=1, solute_mass_unit="ug",
        sample_quantity=1, sample_unit="kg",
    )
    assert result.ppm == pytest.approx(0.001)
    assert result.ppb == pytest.approx(1)


def test_mass_fraction_unit_conversion():
    result = calculate_ppm_ppb(
        basis="mass_fraction", solute_mass=0.5, solute_mass_unit="g",
        sample_quantity=2, sample_unit="kg",
    )
    assert result.ppm == pytest.approx(250)
    assert result.ppb == pytest.approx(250000)


def test_mass_volume_basis_keeps_units_explicit():
    result = calculate_ppm_ppb(
        basis="mass_volume", solute_mass=5, solute_mass_unit="mg",
        sample_quantity=2, sample_unit="L",
    )
    assert result.ppm is None and result.ppb is None
    assert result.concentration_mg_l == pytest.approx(2.5)
    assert result.concentration_ug_l == pytest.approx(2500)
    assert any("density" in note for note in result.notes)


def test_mass_volume_millilitre_conversion():
    result = calculate_ppm_ppb(
        basis="mass_volume", solute_mass=1, solute_mass_unit="mg",
        sample_quantity=500, sample_unit="mL",
    )
    assert result.concentration_mg_l == pytest.approx(2)
    assert result.concentration_ug_l == pytest.approx(2000)


@pytest.mark.parametrize("kwargs", [
    dict(basis="mass_fraction", solute_mass=1, solute_mass_unit="mg", sample_quantity=1, sample_unit="L"),
    dict(basis="mass_volume", solute_mass=1, solute_mass_unit="mg", sample_quantity=1, sample_unit="kg"),
    dict(basis="other", solute_mass=1, solute_mass_unit="mg", sample_quantity=1, sample_unit="kg"),
    dict(basis="mass_fraction", solute_mass=0, solute_mass_unit="mg", sample_quantity=1, sample_unit="kg"),
    dict(basis="mass_fraction", solute_mass=-1, solute_mass_unit="mg", sample_quantity=1, sample_unit="kg"),
    dict(basis="mass_fraction", solute_mass=math.inf, solute_mass_unit="mg", sample_quantity=1, sample_unit="kg"),
    dict(basis="mass_fraction", solute_mass=True, solute_mass_unit="mg", sample_quantity=1, sample_unit="kg"),
    dict(basis="mass_fraction", solute_mass=1, solute_mass_unit="oz", sample_quantity=1, sample_unit="kg"),
    dict(basis="mass_fraction", solute_mass=1, solute_mass_unit="mg", sample_quantity=0, sample_unit="kg"),
])
def test_invalid_inputs_rejected(kwargs):
    with pytest.raises(PpmPpbInputError):
        calculate_ppm_ppb(**kwargs)


def test_steps_and_notes_returned():
    result = calculate_ppm_ppb(
        basis="mass_fraction", solute_mass=1, solute_mass_unit="mg",
        sample_quantity=1, sample_unit="kg",
    )
    assert len(result.calculation_steps) == 5
    assert result.notes


def test_solute_mass_cannot_exceed_total_sample_mass():
    with pytest.raises(PpmPpbInputError, match="cannot exceed"):
        calculate_ppm_ppb(
            basis="mass_fraction", solute_mass=2, solute_mass_unit="g",
            sample_quantity=1, sample_unit="g",
        )
