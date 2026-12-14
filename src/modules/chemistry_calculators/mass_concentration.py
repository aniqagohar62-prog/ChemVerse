"""Mass concentration calculations on an explicit mass-per-volume basis."""
from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Literal


class MassConcentrationInputError(ValueError):
    """Raised when mass-concentration inputs are invalid."""


MassUnit = Literal["ng", "ug", "mg", "g", "kg"]
VolumeUnit = Literal["uL", "mL", "L"]

_MASS_TO_G = {"ng": 1e-9, "ug": 1e-6, "mg": 1e-3, "g": 1.0, "kg": 1e3}
_VOLUME_TO_L = {"uL": 1e-6, "mL": 1e-3, "L": 1.0}


@dataclass(frozen=True)
class MassConcentrationResult:
    solute_mass: float
    solute_mass_unit: str
    solution_volume: float
    solution_volume_unit: str
    solute_mass_g: float
    solution_volume_l: float
    concentration_g_l: float
    concentration_mg_l: float
    concentration_ug_l: float
    concentration_kg_m3: float
    concentration_mg_ml: float
    concentration_ug_ml: float
    concentration_g_ml: float
    calculation_steps: tuple[str, ...]
    notes: tuple[str, ...]


def _positive_finite(value: object, label: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise MassConcentrationInputError(f"{label} must be numeric.")
    number = float(value)
    if not math.isfinite(number) or number <= 0:
        raise MassConcentrationInputError(f"{label} must be positive and finite.")
    return number


def calculate_mass_concentration(
    *,
    solute_mass: float,
    solute_mass_unit: MassUnit,
    solution_volume: float,
    solution_volume_unit: VolumeUnit,
) -> MassConcentrationResult:
    """Calculate solute mass divided by final solution volume.

    Canonical result is g/L. Equivalent units are returned explicitly; no
    density-based conversion to mass fraction, ppm, or ppb is attempted.
    """
    mass = _positive_finite(solute_mass, "Solute mass")
    volume = _positive_finite(solution_volume, "Final solution volume")
    if solute_mass_unit not in _MASS_TO_G:
        raise MassConcentrationInputError("Solute mass unit must be ng, ug, mg, g, or kg.")
    if solution_volume_unit not in _VOLUME_TO_L:
        raise MassConcentrationInputError("Final solution volume unit must be uL, mL, or L.")

    mass_g = mass * _MASS_TO_G[solute_mass_unit]
    volume_l = volume * _VOLUME_TO_L[solution_volume_unit]
    if not math.isfinite(mass_g) or mass_g <= 0:
        raise MassConcentrationInputError("Converted solute mass is outside the supported numeric range.")
    if not math.isfinite(volume_l) or volume_l <= 0:
        raise MassConcentrationInputError("Converted solution volume is outside the supported numeric range.")

    g_l = mass_g / volume_l
    values = {
        "g/L": g_l,
        "mg/L": g_l * 1e3,
        "ug/L": g_l * 1e6,
        "kg/m3": g_l,
        "mg/mL": g_l,
        "ug/mL": g_l * 1e3,
        "g/mL": g_l / 1e3,
    }
    if any(not math.isfinite(value) or value <= 0 for value in values.values()):
        raise MassConcentrationInputError("Calculated concentration is outside the supported numeric range.")

    steps = (
        f"Convert solute mass: {mass:g} {solute_mass_unit} = {mass_g:.12g} g.",
        f"Convert final solution volume: {volume:g} {solution_volume_unit} = {volume_l:.12g} L.",
        f"Mass concentration = mass of solute / final solution volume = {mass_g:.12g} g / {volume_l:.12g} L = {g_l:.12g} g/L.",
        f"Equivalent units: {values['mg/L']:.12g} mg/L; {values['ug/L']:.12g} ug/L; {values['kg/m3']:.12g} kg/m3; {values['mg/mL']:.12g} mg/mL; {values['ug/mL']:.12g} ug/mL; {values['g/mL']:.12g} g/mL.",
    )
    notes = (
        "The denominator is the final total solution volume, not the volume of solvent initially added.",
        "Mass concentration has dimensions of mass per volume; it is not molarity or a dimensionless mass fraction.",
        "No density is assumed. Do not interpret these results as ppm or ppb without the information needed to establish a mass fraction.",
        "No significant-figure rounding policy is applied; displayed values are numerical conversions.",
    )
    return MassConcentrationResult(
        solute_mass=mass, solute_mass_unit=solute_mass_unit,
        solution_volume=volume, solution_volume_unit=solution_volume_unit,
        solute_mass_g=mass_g, solution_volume_l=volume_l,
        concentration_g_l=values["g/L"], concentration_mg_l=values["mg/L"],
        concentration_ug_l=values["ug/L"], concentration_kg_m3=values["kg/m3"],
        concentration_mg_ml=values["mg/mL"], concentration_ug_ml=values["ug/mL"],
        concentration_g_ml=values["g/mL"],
        calculation_steps=steps, notes=notes,
    )
