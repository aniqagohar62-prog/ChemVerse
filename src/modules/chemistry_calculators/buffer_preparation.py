"""Buffer composition and preparation calculations using Henderson-Hasselbalch."""
from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Literal

BufferType = Literal["acidic", "basic"]
_CONC_TO_M = {"M": 1.0, "mM": 1e-3}
_VOLUME_TO_L = {"L": 1.0, "mL": 1e-3}


class BufferPreparationError(ValueError):
    """Raised for invalid or numerically unsupported buffer inputs."""


def _positive(value: object, label: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise BufferPreparationError(f"{label} must be numeric.")
    result = float(value)
    if not math.isfinite(result) or result <= 0:
        raise BufferPreparationError(f"{label} must be positive and finite.")
    return result


@dataclass(frozen=True)
class BufferPreparationResult:
    buffer_type: BufferType
    target_ph: float
    pka: float
    total_concentration_mol_l: float
    final_volume_l: float
    conjugate_pair_ratio: float
    acid_form_concentration_mol_l: float
    base_form_concentration_mol_l: float
    acid_form_amount_mol: float
    base_form_amount_mol: float
    acid_form_molar_mass_g_mol: float | None
    base_form_molar_mass_g_mol: float | None
    acid_form_mass_g: float | None
    base_form_mass_g: float | None
    calculation_steps: tuple[str, ...]
    preparation_instructions: tuple[str, ...]
    notes: tuple[str, ...]


def calculate_buffer_preparation(
    *,
    buffer_type: BufferType,
    target_ph: float,
    pka: float,
    total_concentration: float,
    concentration_unit: str = "M",
    final_volume: float = 1.0,
    volume_unit: str = "L",
    acid_form_molar_mass: float | None = None,
    base_form_molar_mass: float | None = None,
) -> BufferPreparationResult:
    """Calculate conjugate-pair amounts; for basic buffers pKa is that of BH+."""
    if buffer_type not in ("acidic", "basic"):
        raise BufferPreparationError("Buffer type must be acidic or basic.")
    for value, label in ((target_ph, "Target pH"), (pka, "pKa")):
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(float(value)):
            raise BufferPreparationError(f"{label} must be a finite number.")
    c_entered = _positive(total_concentration, "Total buffer concentration")
    v_entered = _positive(final_volume, "Final volume")
    if concentration_unit not in _CONC_TO_M:
        raise BufferPreparationError("Concentration unit must be M or mM.")
    if volume_unit not in _VOLUME_TO_L:
        raise BufferPreparationError("Volume unit must be L or mL.")
    mw_acid = None if acid_form_molar_mass is None else _positive(acid_form_molar_mass, "Acid-form molar mass")
    mw_base = None if base_form_molar_mass is None else _positive(base_form_molar_mass, "Base-form molar mass")
    if (mw_acid is None) != (mw_base is None):
        raise BufferPreparationError("Provide both component molar masses or leave both blank.")

    delta = float(target_ph) - float(pka)
    # Avoid overflow/underflow and meaningless precision in extreme ratios.
    if abs(delta) > 300:
        raise BufferPreparationError("The target pH is too far from pKa for a numerically reliable ratio.")
    ratio = 10.0 ** delta  # [conjugate base]/[weak acid], or [B]/[BH+]
    if not math.isfinite(ratio) or ratio <= 0:
        raise BufferPreparationError("The conjugate-pair ratio is outside the supported numeric range.")

    total_c = c_entered * _CONC_TO_M[concentration_unit]
    volume_l = v_entered * _VOLUME_TO_L[volume_unit]
    total_moles = total_c * volume_l
    if not all(math.isfinite(x) and x > 0 for x in (total_c, volume_l, total_moles)):
        raise BufferPreparationError("Converted concentration, volume, or total amount is outside the supported numeric range.")

    acid_fraction = 1.0 / (1.0 + ratio)
    base_fraction = ratio / (1.0 + ratio)
    acid_c = total_c * acid_fraction
    base_c = total_c * base_fraction
    acid_n = acid_c * volume_l
    base_n = base_c * volume_l
    acid_mass = acid_n * mw_acid if mw_acid is not None else None
    base_mass = base_n * mw_base if mw_base is not None else None
    values = (acid_c, base_c, acid_n, base_n) + (() if acid_mass is None else (acid_mass, base_mass))
    if not all(math.isfinite(x) and x >= 0 for x in values):
        raise BufferPreparationError("One or more calculated component quantities are outside the supported numeric range.")

    if buffer_type == "acidic":
        acid_label, base_label = "weak acid (HA)", "conjugate base (A-)"
        pair_description = "[A-]/[HA]"
    else:
        acid_label, base_label = "conjugate acid (BH+)", "weak base (B)"
        pair_description = "[B]/[BH+]"
    steps = (
        f"Use Henderson-Hasselbalch: pH = pKa + log10({pair_description}).",
        f"Calculate the conjugate-pair ratio: {pair_description} = 10^(pH - pKa) = 10^({float(target_ph):.12g} - {float(pka):.12g}) = {ratio:.12g}.",
        f"Total buffer concentration C_total = {total_c:.12g} mol/L; total final volume = {volume_l:.12g} L.",
        f"Fraction of {acid_label} = 1/(1 + ratio) = {acid_fraction:.12g}; fraction of {base_label} = ratio/(1 + ratio) = {base_fraction:.12g}.",
        f"{acid_label}: concentration = {acid_c:.12g} mol/L; amount = {acid_n:.12g} mol.",
        f"{base_label}: concentration = {base_c:.12g} mol/L; amount = {base_n:.12g} mol.",
    )
    instructions = (
        f"Measure {acid_n:.8g} mol of {acid_label} and {base_n:.8g} mol of {base_label}.",
        "Dissolve the components in less than the required final volume of suitable solvent, mix thoroughly, and transfer to a calibrated volumetric vessel.",
        f"Bring the solution to the final volume of {volume_l:.8g} L with solvent and mix.",
        "Measure the prepared buffer pH with a calibrated pH meter at the intended working temperature; adjust carefully if required and record any adjustment.",
    )
    notes = (
        "Uses the Henderson-Hasselbalch equation and ideal concentration ratios; thermodynamic pH is activity-based, so non-ideal solutions can differ.",
        "For an acidic buffer, pKa is that of HA. For a basic buffer, enter the pKa of the conjugate acid BH+ (not the pKb of B).",
        "The total buffer concentration is defined here as the analytical sum of the two conjugate-pair components.",
        "Useful buffer capacity is generally greatest near pH = pKa; practical buffering is often most effective within approximately pKa ± 1. Ratios far outside this range may give poor buffering even if mathematically calculable.",
        "The calculator reports component mole amounts. Optional molar masses convert these to theoretical masses; choose the correct chemical form, including hydrate/solvate state and purity correction where applicable.",
        "No stock-solution dilution workflow is included; no solvent-volume additivity, density, activity coefficient, temperature dependence, ionic strength, or specific chemical compatibility is modeled.",
        "The calculator treats one conjugate acid-base pair only. Polyprotic systems, multi-component buffer mixtures, competing equilibria, and buffer-capacity calculations are not modeled.",
        "The final pH must be verified experimentally after preparation. The calculator does not predict pH shifts caused by temperature, ionic strength, or reagent activity.",
        "No significant-figure rounding policy is applied.",
    )
    return BufferPreparationResult(
        buffer_type=buffer_type, target_ph=float(target_ph), pka=float(pka),
        total_concentration_mol_l=total_c, final_volume_l=volume_l,
        conjugate_pair_ratio=ratio, acid_form_concentration_mol_l=acid_c,
        base_form_concentration_mol_l=base_c, acid_form_amount_mol=acid_n,
        base_form_amount_mol=base_n, acid_form_molar_mass_g_mol=mw_acid,
        base_form_molar_mass_g_mol=mw_base, acid_form_mass_g=acid_mass,
        base_form_mass_g=base_mass, calculation_steps=steps,
        preparation_instructions=instructions, notes=notes,
    )
