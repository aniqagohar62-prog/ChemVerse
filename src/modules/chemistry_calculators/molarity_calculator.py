"""Molarity calculations from amount of substance or solute mass.

Concentrations are returned in mol/L and mmol/L. Mass-based calculations
reuse ChemVerse's molecular-weight engine and inherit its atomic-weight limits.
"""
from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Literal

from .molecular_weight import FormulaParseError, calculate_molecular_weight

MolarityBasis = Literal["amount", "mass"]
_AMOUNT_TO_MOLES = {"umol": 1e-6, "mmol": 1e-3, "mol": 1.0}
_MASS_TO_GRAMS = {"mg": 1e-3, "g": 1.0, "kg": 1e3}
_VOLUME_TO_LITRES = {"mL": 1e-3, "L": 1.0}


@dataclass(frozen=True)
class MolarityResult:
    """Auditable molarity result with units, steps, and provenance."""
    basis: str
    formula: str | None
    input_quantity: float
    input_unit: str
    volume: float
    volume_unit: str
    amount_mol: float
    concentration_mol_l: float
    concentration_mmol_l: float
    molar_mass_g_mol: float | None
    calculation_steps: tuple[str, ...]
    source: str
    notes: tuple[str, ...]


def calculate_molarity(
    basis: MolarityBasis, quantity: float, unit: str,
    volume: float, volume_unit: str, formula: str | None = None,
) -> MolarityResult:
    """Calculate c = n/V from an amount or a mass of a defined solute."""
    for name, raw in (("Quantity", quantity), ("Volume", volume)):
        if isinstance(raw, bool) or not isinstance(raw, (int, float)):
            raise FormulaParseError(f"{name} must be a numeric value.")
        if not math.isfinite(float(raw)) or float(raw) <= 0:
            raise FormulaParseError(f"{name} must be a positive finite number.")

    value, volume_value = float(quantity), float(volume)
    volume_l = volume_value * _VOLUME_TO_LITRES.get(volume_unit, 0)
    if volume_l <= 0 or not math.isfinite(volume_l):
        raise FormulaParseError("Volume unit must be mL or L.")

    steps: list[str] = []
    molar_mass: float | None = None
    clean_formula: str | None = None
    if basis == "amount":
        if unit not in _AMOUNT_TO_MOLES:
            raise FormulaParseError("For amount-based input, choose umol, mmol, or mol.")
        if formula is not None and formula.strip():
            raise FormulaParseError("Do not enter a formula for amount-based input.")
        amount_mol = value * _AMOUNT_TO_MOLES[unit]
        steps.append(f"Convert amount: {value:g} {unit} = {amount_mol:.12g} mol")
        source = "SI amount-of-substance units; c = n/V"
    elif basis == "mass":
        if unit not in _MASS_TO_GRAMS:
            raise FormulaParseError("For mass-based input, choose mg, g, or kg.")
        if not formula or not formula.strip():
            raise FormulaParseError("Enter the solute formula for mass-to-moles conversion.")
        mw = calculate_molecular_weight(formula)
        molar_mass, clean_formula = mw.molar_mass_g_mol, mw.formula
        mass_g = value * _MASS_TO_GRAMS[unit]
        amount_mol = mass_g / molar_mass
        steps.extend([
            f"Convert solute mass: {value:g} {unit} = {mass_g:.12g} g",
            f"Molar mass of {clean_formula}: {molar_mass:.9g} g/mol",
            f"Amount: n = m/M = {mass_g:.12g} g / {molar_mass:.9g} g/mol = {amount_mol:.12g} mol",
        ])
        source = "ChemVerse molecular-weight engine (RDKit periodic-table atomic weights)"
    else:
        raise FormulaParseError("Choose amount-based or mass-based input.")

    concentration = amount_mol / volume_l
    if not all(math.isfinite(x) and x > 0 for x in (amount_mol, concentration, concentration * 1000)):
        raise FormulaParseError("The calculated molarity is outside the supported numeric range.")
    steps.extend([
        f"Convert solution volume: {volume_value:g} {volume_unit} = {volume_l:.12g} L",
        f"Molarity: c = n/V = {amount_mol:.12g} mol / {volume_l:.12g} L = {concentration:.12g} mol/L",
    ])
    notes = [
        "The entered volume must be the final solution volume, not the volume of solvent before dissolving the solute.",
        "No significant-figure rounding rule is applied; displayed precision is a presentation choice.",
    ]
    if basis == "mass":
        notes.append("Mass-based results inherit the representative atomic-weight and supported-formula limitations of the molecular-weight calculator.")
    return MolarityResult(
        basis=basis, formula=clean_formula, input_quantity=value, input_unit=unit,
        volume=volume_value, volume_unit=volume_unit, amount_mol=amount_mol,
        concentration_mol_l=concentration, concentration_mmol_l=concentration * 1000,
        molar_mass_g_mol=molar_mass, calculation_steps=tuple(steps),
        source=source, notes=tuple(notes),
    )
