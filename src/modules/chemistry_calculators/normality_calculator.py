"""Normality calculations using a user-specified reaction n-factor.

N = equivalents per litre = (amount in mol × n-factor) / solution volume in L.
The n-factor is reaction-dependent and is deliberately never inferred from a
chemical formula by this module.
"""
from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Literal

from .molecular_weight import FormulaParseError, calculate_molecular_weight

NormalityBasis = Literal["amount", "mass"]
_AMOUNT_TO_MOLES = {"umol": 1e-6, "mmol": 1e-3, "mol": 1.0}
_MASS_TO_GRAMS = {"mg": 1e-3, "g": 1.0, "kg": 1e3}
_VOLUME_TO_LITRES = {"mL": 1e-3, "L": 1.0}


class NormalityInputError(FormulaParseError):
    """Raised when normality inputs or units are invalid."""


@dataclass(frozen=True)
class NormalityResult:
    basis: str
    formula: str | None
    input_quantity: float
    input_unit: str
    amount_mol: float
    n_factor: float
    volume: float
    volume_unit: str
    molar_mass_g_mol: float | None
    molarity_mol_l: float
    normality_eq_l: float
    normality_meq_l: float
    calculation_steps: tuple[str, ...]
    source: str
    notes: tuple[str, ...]


def calculate_normality(
    basis: NormalityBasis,
    quantity: float,
    unit: str,
    n_factor: float,
    volume: float,
    volume_unit: str,
    formula: str | None = None,
) -> NormalityResult:
    """Calculate normality from amount or mass and a manually supplied n-factor."""
    for name, raw in (("Solute quantity", quantity), ("n-factor", n_factor), ("Solution volume", volume)):
        if isinstance(raw, bool) or not isinstance(raw, (int, float)):
            raise NormalityInputError(f"{name} must be a numeric value.")
        if not math.isfinite(float(raw)) or float(raw) <= 0:
            raise NormalityInputError(f"{name} must be a positive finite number.")

    value, factor, volume_value = float(quantity), float(n_factor), float(volume)
    if volume_unit not in _VOLUME_TO_LITRES:
        raise NormalityInputError("Solution volume unit must be mL or L.")
    volume_l = volume_value * _VOLUME_TO_LITRES[volume_unit]
    if not math.isfinite(volume_l) or volume_l <= 0:
        raise NormalityInputError("Converted solution volume is outside the supported numeric range.")

    molar_mass: float | None = None
    clean_formula: str | None = None
    steps: list[str] = []
    if basis == "amount":
        if unit not in _AMOUNT_TO_MOLES:
            raise NormalityInputError("For amount-based input, choose umol, mmol, or mol.")
        if formula is not None and formula.strip():
            raise NormalityInputError("Do not enter a chemical formula for amount-based input.")
        amount_mol = value * _AMOUNT_TO_MOLES[unit]
        source = "SI amount-of-substance units; manually supplied reaction n-factor"
        steps.append(f"Convert solute amount: {value:g} {unit} = {amount_mol:.12g} mol")
    elif basis == "mass":
        if unit not in _MASS_TO_GRAMS:
            raise NormalityInputError("For mass-based input, choose mg, g, or kg.")
        if not formula or not formula.strip():
            raise NormalityInputError("Enter the solute chemical formula for mass-to-moles conversion.")
        mw = calculate_molecular_weight(formula)
        molar_mass, clean_formula = mw.molar_mass_g_mol, mw.formula
        mass_g = value * _MASS_TO_GRAMS[unit]
        if not math.isfinite(mass_g) or mass_g <= 0:
            raise NormalityInputError("Converted solute mass is outside the supported numeric range.")
        amount_mol = mass_g / molar_mass
        steps.extend([
            f"Convert solute mass: {value:g} {unit} = {mass_g:.12g} g",
            f"Molar mass of {clean_formula}: {molar_mass:.9g} g/mol",
            f"Amount: n = mass / molar mass = {mass_g:.12g} / {molar_mass:.9g} = {amount_mol:.12g} mol",
        ])
        source = "ChemVerse molecular-weight engine (RDKit periodic-table atomic weights); manually supplied reaction n-factor"
    else:
        raise NormalityInputError("Choose amount-based or mass-based input.")

    if not math.isfinite(amount_mol) or amount_mol <= 0:
        raise NormalityInputError("Calculated amount of solute is outside the supported numeric range.")

    molarity = amount_mol / volume_l
    normality = molarity * factor
    millinormality = normality * 1000.0
    if not all(math.isfinite(x) and x > 0 for x in (molarity, normality, millinormality)):
        raise NormalityInputError("Calculated concentration is outside the supported numeric range.")

    steps.extend([
        f"Convert final solution volume: {volume_value:g} {volume_unit} = {volume_l:.12g} L",
        f"Apply supplied n-factor: {factor:.12g} equivalents per mole",
        f"Molarity: c = n / V = {amount_mol:.12g} mol / {volume_l:.12g} L = {molarity:.12g} mol/L",
        f"Normality: N = c × n-factor = {molarity:.12g} × {factor:.12g} = {normality:.12g} eq/L",
    ])
    notes = [
        "The n-factor is supplied manually and must be selected for the specific balanced reaction and equivalence definition.",
        "The n-factor can differ for the same substance in different reactions; it is not determined from the chemical formula alone.",
        "Use the final total solution volume, not the volume of solvent added.",
        "This calculator does not balance reactions or determine the n-factor automatically.",
        "No significant-figure rounding rule is applied; displayed precision is a presentation choice.",
    ]
    if basis == "mass":
        notes.append("Mass-based results inherit the representative atomic-weight and supported-formula limitations of the molecular-weight calculator.")

    return NormalityResult(
        basis=basis, formula=clean_formula, input_quantity=value, input_unit=unit,
        amount_mol=amount_mol, n_factor=factor, volume=volume_value,
        volume_unit=volume_unit, molar_mass_g_mol=molar_mass,
        molarity_mol_l=molarity, normality_eq_l=normality,
        normality_meq_l=millinormality, calculation_steps=tuple(steps),
        source=source, notes=tuple(notes),
    )
