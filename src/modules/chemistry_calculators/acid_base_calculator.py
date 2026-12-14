"""Concentration-based pH and pOH calculations."""
from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Literal

IonKind = Literal["ph", "poh"]
_CONCENTRATION_TO_MOL_L = {"M": 1.0, "mM": 1e-3, "uM": 1e-6, "nM": 1e-9}


class AcidBaseInputError(ValueError):
    """Raised when an acid-base concentration input is invalid."""


@dataclass(frozen=True)
class AcidBaseResult:
    kind: IonKind
    input_concentration: float
    input_unit: str
    ion_concentration_mol_l: float
    calculated_value: float
    calculation_steps: tuple[str, ...]
    notes: tuple[str, ...]


def _positive_finite(value: object, label: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise AcidBaseInputError(f"{label} must be numeric.")
    number = float(value)
    if not math.isfinite(number) or number <= 0:
        raise AcidBaseInputError(f"{label} must be positive and finite.")
    return number


def _calculate(kind: IonKind, concentration: float, unit: str) -> AcidBaseResult:
    entered = _positive_finite(concentration, "Ion concentration")
    if unit not in _CONCENTRATION_TO_MOL_L:
        raise AcidBaseInputError("Concentration unit must be M, mM, uM, or nM.")

    mol_l = entered * _CONCENTRATION_TO_MOL_L[unit]
    if not math.isfinite(mol_l) or mol_l <= 0:
        raise AcidBaseInputError("Converted ion concentration is outside the supported numeric range.")

    label = "hydrogen-ion" if kind == "ph" else "hydroxide-ion"
    symbol = "[H+]" if kind == "ph" else "[OH-]"
    result_label = "pH" if kind == "ph" else "pOH"
    value = -math.log10(mol_l)
    if not math.isfinite(value):
        raise AcidBaseInputError("The calculated value is outside the supported numeric range.")

    steps = (
        f"Convert {label} concentration: {entered:.12g} {unit} = {mol_l:.12g} mol/L.",
        f"Apply {result_label} = -log10({symbol}).",
        f"{result_label} = -log10({mol_l:.12g}) = {value:.12g}.",
    )
    notes = (
        "This calculator uses concentration as an approximation to ion activity. Thermodynamic pH/pOH is defined using activity; non-ideal solution effects are not modeled.",
        "The result is not restricted to the 0-14 interval; values outside that interval can occur for sufficiently concentrated solutions or under nonstandard conditions.",
        "No temperature, ionic-strength, activity-coefficient, or electrode calibration correction is applied.",
        "The pH + pOH = 14 relationship is not assumed. The ion-product constant of water depends on temperature and solution conditions.",
        "No display significant-figure policy is applied; the numerical result is returned without deliberate rounding.",
    )
    return AcidBaseResult(kind, entered, unit, mol_l, value, steps, notes)


def calculate_ph(*, hydrogen_ion_concentration: float, unit: str = "M") -> AcidBaseResult:
    """Calculate concentration-based pH from [H+] in mol/L or a supported subunit."""
    return _calculate("ph", hydrogen_ion_concentration, unit)


def calculate_poh(*, hydroxide_ion_concentration: float, unit: str = "M") -> AcidBaseResult:
    """Calculate concentration-based pOH from [OH-] in mol/L or a supported subunit."""
    return _calculate("poh", hydroxide_ion_concentration, unit)


@dataclass(frozen=True)
class IonConcentrationResult:
    kind: Literal["hydrogen_ion", "hydroxide_ion"]
    input_value: float
    calculated_value: float
    concentration_mol_l: float
    concentration_mmol_l: float
    concentration_umol_l: float
    concentration_nmol_l: float
    calculation_steps: tuple[str, ...]
    notes: tuple[str, ...]


def _calculate_ion_concentration(kind: Literal["hydrogen_ion", "hydroxide_ion"], value: float) -> IonConcentrationResult:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise AcidBaseInputError("The pH/pOH value must be numeric.")
    number = float(value)
    if not math.isfinite(number):
        raise AcidBaseInputError("The pH/pOH value must be finite.")

    # Invert the concentration-based logarithmic equation. Reject floating-point
    # overflow/underflow rather than returning a misleading zero or infinity.
    try:
        mol_l = 10.0 ** (-number)
    except OverflowError as exc:
        raise AcidBaseInputError("The calculated concentration is outside the supported numeric range.") from exc
    if not math.isfinite(mol_l) or mol_l <= 0:
        raise AcidBaseInputError("The calculated concentration is outside the supported numeric range.")

    ion = "hydrogen-ion" if kind == "hydrogen_ion" else "hydroxide-ion"
    label = "pH" if kind == "hydrogen_ion" else "pOH"
    symbol = "[H+]" if kind == "hydrogen_ion" else "[OH-]"
    mmol_l = mol_l * 1e3
    umol_l = mol_l * 1e6
    nmol_l = mol_l * 1e9
    if not all(math.isfinite(x) for x in (mmol_l, umol_l, nmol_l)):
        raise AcidBaseInputError("One or more converted concentration values are outside the supported numeric range.")

    steps = (
        f"Start with {label} = {number:.12g}.",
        f"Rearrange {label} = -log10({symbol}) to {symbol} = 10^(-{label}).",
        f"{symbol} = 10^(-({number:.12g})) = {mol_l:.12g} mol/L.",
        f"Convert to mmol/L, umol/L, and nmol/L by multiplying mol/L by 10^3, 10^6, and 10^9, respectively.",
    )
    notes = (
        "The inverse logarithmic equation gives an activity-based quantity when pH/pOH is thermodynamic. This calculator reports concentration by assuming the relevant activity coefficient is approximately 1.",
        "Actual ion concentration can differ from the reported estimate in non-ideal solutions; ionic strength, solvent, temperature, and activity coefficients are not modeled.",
        "No pH + pOH = 14 assumption is used. The relationship depends on the temperature- and condition-dependent ion-product constant of water.",
        "Input pH/pOH is not artificially restricted to 0-14. The result is rejected only if it falls outside the representable positive finite numeric range.",
        "No significant-figure rounding policy is applied.",
    )
    return IonConcentrationResult(
        kind=kind, input_value=number, calculated_value=mol_l,
        concentration_mol_l=mol_l, concentration_mmol_l=mmol_l,
        concentration_umol_l=umol_l, concentration_nmol_l=nmol_l,
        calculation_steps=steps, notes=notes,
    )


def calculate_hydrogen_ion_concentration(*, ph: float) -> IonConcentrationResult:
    """Estimate [H+] in mol/L from pH, assuming activity coefficient approximately 1."""
    return _calculate_ion_concentration("hydrogen_ion", ph)


def calculate_hydroxide_ion_concentration(*, poh: float) -> IonConcentrationResult:
    """Estimate [OH-] in mol/L from pOH, assuming activity coefficient approximately 1."""
    return _calculate_ion_concentration("hydroxide_ion", poh)


@dataclass(frozen=True)
class StrongAcidBaseResult:
    kind: Literal["strong_acid", "strong_base"]
    concentration_mol_l: float
    equivalents_per_formula_unit: float
    ion_concentration_mol_l: float
    calculated_value: float
    calculation_steps: tuple[str, ...]
    notes: tuple[str, ...]


def calculate_strong_acid_base(*, kind: Literal["strong_acid", "strong_base"],
                               concentration: float, unit: str = "M",
                               equivalents_per_formula_unit: float = 1.0) -> StrongAcidBaseResult:
    """Ideal complete-dissociation estimate for a single strong acid or base."""
    c = _positive_finite(concentration, "Analytical concentration")
    n = _positive_finite(equivalents_per_formula_unit, "Equivalents per formula unit")
    if kind not in ("strong_acid", "strong_base"):
        raise AcidBaseInputError("Kind must be strong_acid or strong_base.")
    if unit not in _CONCENTRATION_TO_MOL_L:
        raise AcidBaseInputError("Concentration unit must be M, mM, uM, or nM.")
    mol_l = c * _CONCENTRATION_TO_MOL_L[unit]
    ion = mol_l * n
    if not math.isfinite(ion) or ion <= 0:
        raise AcidBaseInputError("Calculated ion concentration is outside the supported numeric range.")
    value = -math.log10(ion)
    label = "pH" if kind == "strong_acid" else "pOH"
    ion_symbol = "[H+]" if kind == "strong_acid" else "[OH-]"
    steps = (
        f"Convert analytical concentration: {c:.12g} {unit} = {mol_l:.12g} mol/L.",
        f"Assume complete dissociation and {n:.12g} {ion_symbol} equivalents per formula unit.",
        f"{ion_symbol} = {mol_l:.12g} × {n:.12g} = {ion:.12g} mol/L.",
        f"{label} = -log10({ion:.12g}) = {value:.12g}.",
    )
    notes = (
        "Ideal complete-dissociation model for one strong acid or one strong base; the entered equivalence factor must reflect its formula and stoichiometry.",
        "Water autoionization is neglected. This approximation may fail for very dilute solutions where water contributes materially.",
        "Concentration is used in place of activity; activity coefficients, ionic strength, temperature, and non-ideal behavior are not modeled.",
        "For a strong base, pOH is calculated directly. pH is not inferred using a fixed pH + pOH = 14 relation.",
        "No significant-figure rounding policy is applied.",
    )
    return StrongAcidBaseResult(kind, mol_l, n, ion, value, steps, notes)


@dataclass(frozen=True)
class WeakAcidBaseResult:
    kind: Literal["weak_acid", "weak_base"]
    analytical_concentration_mol_l: float
    equilibrium_constant: float
    ion_concentration_mol_l: float
    undissociated_concentration_mol_l: float
    calculated_value: float
    dissociation_fraction: float
    calculation_steps: tuple[str, ...]
    notes: tuple[str, ...]


def calculate_weak_acid_base(*, kind: Literal["weak_acid", "weak_base"],
                             concentration: float, equilibrium_constant: float,
                             unit: str = "M") -> WeakAcidBaseResult:
    """Exact quadratic equilibrium for a single monoprotic weak acid/base."""
    c_entered = _positive_finite(concentration, "Analytical concentration")
    k = _positive_finite(equilibrium_constant, "Ka or Kb")
    if kind not in ("weak_acid", "weak_base"):
        raise AcidBaseInputError("Kind must be weak_acid or weak_base.")
    if unit not in _CONCENTRATION_TO_MOL_L:
        raise AcidBaseInputError("Concentration unit must be M, mM, uM, or nM.")
    c = c_entered * _CONCENTRATION_TO_MOL_L[unit]
    if not math.isfinite(c) or c <= 0:
        raise AcidBaseInputError("Converted analytical concentration is outside the supported numeric range.")
    # Stable quadratic root: x = 2KC / (K + sqrt(K^2 + 4KC)).
    discriminant_root = math.hypot(k, 2.0 * math.sqrt(k) * math.sqrt(c))
    x = (2.0 * k * c) / (k + discriminant_root)
    remaining = c - x
    if not all(math.isfinite(v) for v in (x, remaining)) or x <= 0 or remaining < 0:
        raise AcidBaseInputError("Equilibrium solution is outside the supported numeric range.")
    value = -math.log10(x)
    fraction = x / c
    label = "pH" if kind == "weak_acid" else "pOH"
    ion = "[H+]" if kind == "weak_acid" else "[OH-]"
    constant = "Ka" if kind == "weak_acid" else "Kb"
    steps = (
        f"Convert analytical concentration: {c_entered:.12g} {unit} = {c:.12g} mol/L.",
        f"Set up {constant} = x²/(C - x) for a single monoprotic weak {'acid' if kind == 'weak_acid' else 'base'}.",
        f"Solve the quadratic exactly: x = {ion} = {x:.12g} mol/L.",
        f"Undissociated species at equilibrium = C - x = {remaining:.12g} mol/L.",
        f"Dissociation fraction = x/C = {fraction:.12g} ({fraction * 100:.8g}%).",
        f"{label} = -log10({ion}) = {value:.12g}.",
    )
    notes = (
        "Uses the exact quadratic equilibrium solution, not the small-x approximation.",
        "Assumes one monoprotic weak acid or one monoprotic weak base in water, ideal concentration behavior, and a single dissociation equilibrium.",
        "Water autoionization is neglected; results may be inaccurate for very dilute solutions.",
        "Activity coefficients, temperature dependence of Ka/Kb, ionic strength, and non-ideal solution effects are not modeled.",
        "Polyprotic acid/base systems are not supported.",
        "Buffer solutions and buffer-capacity calculations are not supported.",
        "Mixtures containing multiple acids or bases are not supported.",
        "Coupled equilibria and interactions among multiple acid-base species are not modeled.",
        "For a weak base, pOH is calculated directly; pH is not inferred from a fixed pH + pOH = 14 assumption.",
        "No significant-figure rounding policy is applied.",
    )
    return WeakAcidBaseResult(kind, c, k, x, remaining, value, fraction, steps, notes)
