import math

import pytest

from src.modules.chemistry_calculators.acid_base_calculator import (
    AcidBaseInputError,
    calculate_strong_acid_base,
    calculate_weak_acid_base,
)


def test_strong_monoprotic_acid_known_value():
    result = calculate_strong_acid_base(kind="strong_acid", concentration=0.1)
    assert result.ion_concentration_mol_l == pytest.approx(0.1)
    assert result.calculated_value == pytest.approx(1.0)


def test_strong_base_stoichiometric_equivalents():
    result = calculate_strong_acid_base(kind="strong_base", concentration=0.1,
                                        equivalents_per_formula_unit=2)
    assert result.ion_concentration_mol_l == pytest.approx(0.2)
    assert result.calculated_value == pytest.approx(-math.log10(0.2))


def test_strong_concentration_unit_conversion():
    result = calculate_strong_acid_base(kind="strong_acid", concentration=100,
                                        unit="mM")
    assert result.calculated_value == pytest.approx(1.0)


@pytest.mark.parametrize("kwargs", [
    {"kind": "unknown", "concentration": 0.1},
    {"kind": "strong_acid", "concentration": 0},
    {"kind": "strong_acid", "concentration": 0.1, "equivalents_per_formula_unit": 0},
    {"kind": "strong_acid", "concentration": 0.1, "unit": "kg"},
])
def test_strong_invalid_inputs(kwargs):
    with pytest.raises(AcidBaseInputError):
        calculate_strong_acid_base(**kwargs)


def test_weak_acid_acetic_acid_example():
    result = calculate_weak_acid_base(kind="weak_acid", concentration=0.1,
                                      equilibrium_constant=1.8e-5)
    assert result.ion_concentration_mol_l == pytest.approx(0.001332, rel=2e-3)
    assert result.calculated_value == pytest.approx(2.876, abs=0.002)
    assert result.undissociated_concentration_mol_l > 0
    assert 0 < result.dissociation_fraction < 1


def test_weak_base_ammonia_example():
    result = calculate_weak_acid_base(kind="weak_base", concentration=0.1,
                                      equilibrium_constant=1.8e-5)
    assert result.ion_concentration_mol_l == pytest.approx(0.001332, rel=2e-3)
    assert result.calculated_value == pytest.approx(2.876, abs=0.002)


def test_weak_equilibrium_exact_high_dissociation_limit():
    result = calculate_weak_acid_base(kind="weak_acid", concentration=1e-6,
                                      equilibrium_constant=1e-2)
    assert result.dissociation_fraction > 0.99


def test_weak_equilibrium_unit_conversion():
    result = calculate_weak_acid_base(kind="weak_acid", concentration=100,
                                      unit="mM", equilibrium_constant=1.8e-5)
    assert result.analytical_concentration_mol_l == pytest.approx(0.1)


@pytest.mark.parametrize("kwargs", [
    {"kind": "weak_acid", "concentration": 0, "equilibrium_constant": 1e-5},
    {"kind": "weak_acid", "concentration": 0.1, "equilibrium_constant": 0},
    {"kind": "weak_polyprotic", "concentration": 0.1, "equilibrium_constant": 1e-5},
    {"kind": "weak_acid", "concentration": 0.1, "equilibrium_constant": 1e-5, "unit": "g"},
])
def test_weak_invalid_inputs(kwargs):
    with pytest.raises(AcidBaseInputError):
        calculate_weak_acid_base(**kwargs)


def test_weak_notes_state_scope_limitations():
    result = calculate_weak_acid_base(kind="weak_acid", concentration=0.1,
                                      equilibrium_constant=1.8e-5)
    joined = " ".join(result.notes).lower()
    assert "polyprotic" in joined
    assert "buffer" in joined
    assert "mixtures" in joined
