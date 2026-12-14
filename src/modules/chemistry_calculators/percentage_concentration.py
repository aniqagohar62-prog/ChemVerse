"""Percentage concentration calculations for w/w, w/v, and v/v bases."""
from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Literal

from .molecular_weight import FormulaParseError

ConcentrationType = Literal["w_w", "w_v", "v_v"]
_MASS_TO_GRAMS = {"mg": 1e-3, "g": 1.0, "kg": 1e3}
_SOLUTE_VOLUME_TO_ML = {"uL": 1e-3, "mL": 1.0, "L": 1e3}
_SOLUTION_VOLUME_TO_ML = {"mL": 1.0, "L": 1e3}


class PercentageConcentrationInputError(FormulaParseError):
    """Raised for invalid percentage-concentration inputs."""


@dataclass(frozen=True)
class PercentageConcentrationResult:
    concentration_type: str
    percentage: float
    solute_quantity: float
    solute_unit: str
    solution_quantity: float
    solution_unit: str
    solute_normalized: float
    solution_normalized: float
    normalized_unit: str
    calculation_steps: tuple[str, ...]
    notes: tuple[str, ...]


def calculate_percentage_concentration(
    concentration_type: ConcentrationType,
    solute_quantity: float,
    solute_unit: str,
    solution_quantity: float,
    solution_unit: str,
) -> PercentageConcentrationResult:
    """Calculate percent concentration using total solution mass or volume."""
    for label, raw in (("Solute quantity", solute_quantity), ("Solution quantity", solution_quantity)):
        if isinstance(raw, bool) or not isinstance(raw, (int, float)):
            raise PercentageConcentrationInputError(f"{label} must be numeric.")
        if not math.isfinite(float(raw)) or float(raw) <= 0:
            raise PercentageConcentrationInputError(f"{label} must be a positive finite number.")

    solute_value, solution_value = float(solute_quantity), float(solution_quantity)
    steps: list[str] = []

    if concentration_type == "w_w":
        if solute_unit not in _MASS_TO_GRAMS or solution_unit not in _MASS_TO_GRAMS:
            raise PercentageConcentrationInputError("For % w/w, solute and total solution must both use mass units: mg, g, or kg.")
        solute_g = solute_value * _MASS_TO_GRAMS[solute_unit]
        solution_g = solution_value * _MASS_TO_GRAMS[solution_unit]
        if not math.isfinite(solute_g) or not math.isfinite(solution_g):
            raise PercentageConcentrationInputError("Converted mass is outside the supported numeric range.")
        if solute_g > solution_g:
            raise PercentageConcentrationInputError("Solute mass cannot exceed total solution mass for % w/w.")
        percentage = solute_g / solution_g * 100.0
        steps.extend([
            f"Convert solute mass: {solute_value:g} {solute_unit} = {solute_g:.12g} g",
            f"Convert total solution mass: {solution_value:g} {solution_unit} = {solution_g:.12g} g",
            f"% w/w = (mass of solute / mass of solution) × 100 = ({solute_g:.12g} / {solution_g:.12g}) × 100 = {percentage:.12g}%",
        ])
        normalized_solute, normalized_solution, normalized_unit = solute_g, solution_g, "g"
        notes = ("The denominator is the total mass of the solution, not the solvent mass.",)

    elif concentration_type == "w_v":
        if solute_unit not in _MASS_TO_GRAMS:
            raise PercentageConcentrationInputError("For % w/v, solute mass unit must be mg, g, or kg.")
        if solution_unit not in _SOLUTION_VOLUME_TO_ML:
            raise PercentageConcentrationInputError("For % w/v, final solution volume unit must be mL or L.")
        solute_g = solute_value * _MASS_TO_GRAMS[solute_unit]
        solution_ml = solution_value * _SOLUTION_VOLUME_TO_ML[solution_unit]
        if not math.isfinite(solute_g) or not math.isfinite(solution_ml) or solute_g <= 0 or solution_ml <= 0:
            raise PercentageConcentrationInputError("Converted mass or volume is outside the supported numeric range.")
        percentage = solute_g / solution_ml * 100.0
        steps.extend([
            f"Convert solute mass: {solute_value:g} {solute_unit} = {solute_g:.12g} g",
            f"Convert final solution volume: {solution_value:g} {solution_unit} = {solution_ml:.12g} mL",
            f"% w/v = (mass of solute in g / final solution volume in mL) × 100 = ({solute_g:.12g} / {solution_ml:.12g}) × 100 = {percentage:.12g}%",
        ])
        normalized_solute, normalized_solution, normalized_unit = solute_g, solution_ml, "g per mL"
        notes = ("% w/v means grams of solute per 100 mL of final solution; it is not a mass fraction.",)

    elif concentration_type == "v_v":
        if solute_unit not in _SOLUTE_VOLUME_TO_ML:
            raise PercentageConcentrationInputError("For % v/v, solute volume unit must be uL, mL, or L.")
        if solution_unit not in _SOLUTION_VOLUME_TO_ML:
            raise PercentageConcentrationInputError("For % v/v, final solution volume unit must be mL or L.")
        solute_ml = solute_value * _SOLUTE_VOLUME_TO_ML[solute_unit]
        solution_ml = solution_value * _SOLUTION_VOLUME_TO_ML[solution_unit]
        if not math.isfinite(solute_ml) or not math.isfinite(solution_ml):
            raise PercentageConcentrationInputError("Converted volume is outside the supported numeric range.")
        if solute_ml > solution_ml:
            raise PercentageConcentrationInputError("Solute volume cannot exceed total solution volume for % v/v.")
        percentage = solute_ml / solution_ml * 100.0
        steps.extend([
            f"Convert solute volume: {solute_value:g} {solute_unit} = {solute_ml:.12g} mL",
            f"Convert total solution volume: {solution_value:g} {solution_unit} = {solution_ml:.12g} mL",
            f"% v/v = (volume of solute / final solution volume) × 100 = ({solute_ml:.12g} / {solution_ml:.12g}) × 100 = {percentage:.12g}%",
        ])
        normalized_solute, normalized_solution, normalized_unit = solute_ml, solution_ml, "mL"
        notes = ("The denominator is the final total solution volume, not the volume of solvent added. Volumes are used as reported; volume contraction or expansion is not modelled.",)

    else:
        raise PercentageConcentrationInputError("Choose % w/w, % w/v, or % v/v.")

    if not math.isfinite(percentage) or percentage <= 0:
        raise PercentageConcentrationInputError("Calculated percentage is outside the supported numeric range.")

    notes = notes + ("No significant-figure rounding rule is applied; displayed precision is a presentation choice.",)
    return PercentageConcentrationResult(
        concentration_type=concentration_type, percentage=percentage,
        solute_quantity=solute_value, solute_unit=solute_unit,
        solution_quantity=solution_value, solution_unit=solution_unit,
        solute_normalized=normalized_solute, solution_normalized=normalized_solution,
        normalized_unit=normalized_unit, calculation_steps=tuple(steps), notes=notes,
    )
