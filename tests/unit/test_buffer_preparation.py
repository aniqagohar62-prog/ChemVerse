import math

import pytest

from src.modules.chemistry_calculators.buffer_preparation import (
    BufferPreparationError,
    calculate_buffer_preparation,
)


def test_acidic_buffer_equal_pair_at_pka():
    result = calculate_buffer_preparation(
        buffer_type="acidic", target_ph=4.76, pka=4.76,
        total_concentration=0.1, final_volume=1.0,
    )
    assert result.conjugate_pair_ratio == pytest.approx(1.0)
    assert result.acid_form_concentration_mol_l == pytest.approx(0.05)
    assert result.base_form_concentration_mol_l == pytest.approx(0.05)
    assert result.acid_form_amount_mol == pytest.approx(0.05)
    assert result.base_form_amount_mol == pytest.approx(0.05)


def test_acidic_buffer_ratio_and_optional_masses():
    result = calculate_buffer_preparation(
        buffer_type="acidic", target_ph=5.76, pka=4.76,
        total_concentration=100, concentration_unit="mM",
        final_volume=100, volume_unit="mL",
        acid_form_molar_mass=60.05, base_form_molar_mass=82.03,
    )
    assert result.conjugate_pair_ratio == pytest.approx(10.0)
    assert result.acid_form_amount_mol == pytest.approx(0.1 / 11 * 0.1)
    assert result.base_form_amount_mol == pytest.approx(1.0 / 11 * 0.1)
    assert result.acid_form_mass_g == pytest.approx(result.acid_form_amount_mol * 60.05)
    assert result.base_form_mass_g == pytest.approx(result.base_form_amount_mol * 82.03)


def test_basic_buffer_uses_conjugate_acid_pka():
    result = calculate_buffer_preparation(
        buffer_type="basic", target_ph=9.25, pka=9.25,
        total_concentration=0.2, final_volume=0.5,
    )
    assert result.conjugate_pair_ratio == pytest.approx(1.0)
    assert result.acid_form_amount_mol == pytest.approx(0.05)
    assert result.base_form_amount_mol == pytest.approx(0.05)


def test_component_amounts_sum_to_total_buffer_moles():
    result = calculate_buffer_preparation(
        buffer_type="acidic", target_ph=6.0, pka=4.76,
        total_concentration=0.05, final_volume=0.25,
    )
    assert result.acid_form_amount_mol + result.base_form_amount_mol == pytest.approx(0.0125)


@pytest.mark.parametrize("kwargs", [
    {"buffer_type": "unknown", "target_ph": 5, "pka": 5, "total_concentration": 0.1},
    {"buffer_type": "acidic", "target_ph": float("nan"), "pka": 5, "total_concentration": 0.1},
    {"buffer_type": "acidic", "target_ph": 5, "pka": 5, "total_concentration": 0},
    {"buffer_type": "acidic", "target_ph": 5, "pka": 5, "total_concentration": 0.1, "concentration_unit": "g/L"},
    {"buffer_type": "acidic", "target_ph": 5, "pka": 5, "total_concentration": 0.1, "volume_unit": "m3"},
    {"buffer_type": "acidic", "target_ph": 400, "pka": 5, "total_concentration": 0.1},
    {"buffer_type": "acidic", "target_ph": 5, "pka": 5, "total_concentration": 0.1, "acid_form_molar_mass": 60},
])
def test_invalid_buffer_inputs(kwargs):
    with pytest.raises(BufferPreparationError):
        calculate_buffer_preparation(**kwargs)


def test_preparation_steps_and_limitations_are_present():
    result = calculate_buffer_preparation(
        buffer_type="acidic", target_ph=4.76, pka=4.76,
        total_concentration=0.1,
    )
    assert len(result.preparation_instructions) >= 3
    joined = " ".join(result.notes).lower()
    assert "polyprotic" in joined
    assert "buffer-capacity" in joined
    assert "activity" in joined
