"""PPM/PPB calculations on explicit mass-fraction or mass-concentration bases."""
from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Literal


class PpmPpbInputError(ValueError):
    """Raised when ppm/ppb calculator inputs are invalid."""


Basis = Literal["mass_fraction", "mass_volume"]

_SOLUTE_TO_MG = {"ng": 1e-6, "ug": 1e-3, "mg": 1.0, "g": 1e3}
_SAMPLE_MASS_TO_KG = {"mg": 1e-6, "g": 1e-3, "kg": 1.0}
_SAMPLE_VOLUME_TO_L = {"mL": 1e-3, "L": 1.0}


@dataclass(frozen=True)
class PpmPpbResult:
    basis: str
    solute_mass: float
    solute_mass_unit: str
    sample_quantity: float
    sample_unit: str
    solute_mass_mg: float
    sample_normalized: float
    normalized_sample_unit: str
    ppm: float | None
    ppb: float | None
    concentration_mg_l: float | None
    concentration_ug_l: float | None
    calculation_steps: tuple[str, ...]
    notes: tuple[str, ...]


def _positive_finite(value: object, label: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise PpmPpbInputError(f"{label} must be numeric.")
    number = float(value)
    if not math.isfinite(number) or number <= 0:
        raise PpmPpbInputError(f"{label} must be positive and finite.")
    return number


def calculate_ppm_ppb(
    *,
    basis: Basis,
    solute_mass: float,
    solute_mass_unit: str,
    sample_quantity: float,
    sample_unit: str,
) -> PpmPpbResult:
    """Calculate mass fraction (mg/kg -> ppm, ppb) or mass concentration (mg/L, ug/L).

    PPM/PPB are treated as dimensionless mass fractions only on the mass/mass basis.
    A mass/volume result is kept in mg/L and ug/L; density is required to convert it
    to a mass fraction, so no implicit aqueous-density approximation is applied.
    """
    solute = _positive_finite(solute_mass, "Solute mass")
    sample = _positive_finite(sample_quantity, "Sample quantity")
    if solute_mass_unit not in _SOLUTE_TO_MG:
        raise PpmPpbInputError("Solute mass unit must be ng, ug, mg, or g.")
    solute_mg = solute * _SOLUTE_TO_MG[solute_mass_unit]
    if not math.isfinite(solute_mg) or solute_mg <= 0:
        raise PpmPpbInputError("Converted solute mass is outside the supported numeric range.")

    if basis == "mass_fraction":
        if sample_unit not in _SAMPLE_MASS_TO_KG:
            raise PpmPpbInputError("For mass fraction, sample mass unit must be mg, g, or kg.")
        sample_normalized = sample * _SAMPLE_MASS_TO_KG[sample_unit]
        normalized_unit = "kg"
        if not math.isfinite(sample_normalized) or sample_normalized <= 0:
            raise PpmPpbInputError("Converted sample mass is outside the supported numeric range.")
        solute_kg = solute_mg / 1e6
        if solute_kg > sample_normalized:
            raise PpmPpbInputError("Solute mass cannot exceed the total sample mass.")
        ratio = solute_kg / sample_normalized  # kg solute / kg sample
        ppm = ratio * 1e6
        ppb = ratio * 1e9
        if not math.isfinite(ppm) or not math.isfinite(ppb):
            raise PpmPpbInputError("Calculated concentration is outside the supported numeric range.")
        steps = (
            f"Convert solute mass: {solute:g} {solute_mass_unit} = {solute_mg:.12g} mg.",
            f"Convert sample mass: {sample:g} {sample_unit} = {sample_normalized:.12g} kg.",
            f"Mass fraction = ({solute_mg:.12g} mg / 1,000,000 mg per kg) / {sample_normalized:.12g} kg = {ratio:.12g} kg/kg.",
            f"ppm = mass fraction × 10^6 = {ppm:.12g} ppm.",
            f"ppb = mass fraction × 10^9 = {ppb:.12g} ppb.",
        )
        notes = (
            "On this basis, ppm means mg of solute per kg of total sample (mg/kg); ppb means ug/kg.",
            "The denominator is the total sample mass, not solvent mass unless the sample itself is the solvent.",
            "All solute and sample quantities must refer to the same representative sample.",
            "No significant-figure rounding policy is applied.",
        )
        return PpmPpbResult(
            basis=basis, solute_mass=solute, solute_mass_unit=solute_mass_unit,
            sample_quantity=sample, sample_unit=sample_unit, solute_mass_mg=solute_mg,
            sample_normalized=sample_normalized, normalized_sample_unit=normalized_unit,
            ppm=ppm, ppb=ppb, concentration_mg_l=None, concentration_ug_l=None,
            calculation_steps=steps, notes=notes,
        )

    if basis == "mass_volume":
        if sample_unit not in _SAMPLE_VOLUME_TO_L:
            raise PpmPpbInputError("For mass/volume concentration, sample volume unit must be mL or L.")
        sample_normalized = sample * _SAMPLE_VOLUME_TO_L[sample_unit]
        if not math.isfinite(sample_normalized) or sample_normalized <= 0:
            raise PpmPpbInputError("Converted sample volume is outside the supported numeric range.")
        mg_l = solute_mg / sample_normalized
        ug_l = mg_l * 1000.0
        if not math.isfinite(mg_l) or not math.isfinite(ug_l):
            raise PpmPpbInputError("Calculated concentration is outside the supported numeric range.")
        steps = (
            f"Convert solute mass: {solute:g} {solute_mass_unit} = {solute_mg:.12g} mg.",
            f"Convert sample volume: {sample:g} {sample_unit} = {sample_normalized:.12g} L.",
            f"Mass concentration = {solute_mg:.12g} mg / {sample_normalized:.12g} L = {mg_l:.12g} mg/L.",
            f"Convert mg/L to ug/L: {mg_l:.12g} × 1000 = {ug_l:.12g} ug/L.",
        )
        notes = (
            "This basis reports mass concentration as mg/L and ug/L, not as dimensionless ppm or ppb.",
            "Converting mg/L or ug/L to mass-fraction ppm or ppb requires the solution density; no density is assumed.",
            "The denominator is the final total sample volume.",
            "No significant-figure rounding policy is applied.",
        )
        return PpmPpbResult(
            basis=basis, solute_mass=solute, solute_mass_unit=solute_mass_unit,
            sample_quantity=sample, sample_unit=sample_unit, solute_mass_mg=solute_mg,
            sample_normalized=sample_normalized, normalized_sample_unit="L",
            ppm=None, ppb=None, concentration_mg_l=mg_l, concentration_ug_l=ug_l,
            calculation_steps=steps, notes=notes,
        )

    raise PpmPpbInputError("Basis must be mass_fraction or mass_volume.")
