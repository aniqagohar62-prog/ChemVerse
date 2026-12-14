import math
import pytest

from src.modules.chemistry_calculators.mole_fraction import (
    MoleFractionComponent, MoleFractionInputError, calculate_mole_fractions,
)


def c(name, amount, unit="mol"):
    return MoleFractionComponent(name, amount, unit)


def test_binary_equal_amounts_have_equal_fractions():
    result = calculate_mole_fractions([c("A", 1), c("B", 1)])
    assert [x.mole_fraction for x in result.components] == pytest.approx([0.5, 0.5])
    assert result.fraction_sum == pytest.approx(1.0)


def test_binary_three_to_one_ratio():
    result = calculate_mole_fractions([c("A", 3), c("B", 1)])
    assert [x.mole_fraction for x in result.components] == pytest.approx([0.75, 0.25])


def test_multicomponent_mixture_and_units():
    result = calculate_mole_fractions([c("A", 1), c("B", 500, "mmol"), c("C", 250000, "umol")])
    assert [x.amount_mol for x in result.components] == pytest.approx([1, 0.5, 0.25])
    assert [x.mole_fraction for x in result.components] == pytest.approx([4/7, 2/7, 1/7])


def test_unit_scale_invariance():
    a = calculate_mole_fractions([c("A", 1, "mol"), c("B", 2, "mol")])
    b = calculate_mole_fractions([c("A", 1000, "mmol"), c("B", 2000000, "umol")])
    assert [x.mole_fraction for x in a.components] == pytest.approx([x.mole_fraction for x in b.components])


@pytest.mark.parametrize("components", [
    [], [c("A", 1)], [c("A", 1)] * 21,
    [c("A", 1), c("a", 2)],
    [c("", 1), c("B", 2)],
    [c("A", 0), c("B", 1)],
    [c("A", -1), c("B", 1)],
    [c("A", math.inf), c("B", 1)],
    [c("A", math.nan), c("B", 1)],
    [c("A", True), c("B", 1)],
    [c("A", 1, "g"), c("B", 1)],
])
def test_invalid_component_data_rejected(components):
    with pytest.raises(MoleFractionInputError):
        calculate_mole_fractions(components)


def test_duplicate_component_names_are_rejected_case_insensitively():
    with pytest.raises(MoleFractionInputError, match="unique"):
        calculate_mole_fractions([c("Water", 1), c("water", 2)])


def test_steps_and_notes_are_returned():
    result = calculate_mole_fractions([c("A", 1), c("B", 2)])
    assert len(result.calculation_steps) >= 4
    assert result.notes
