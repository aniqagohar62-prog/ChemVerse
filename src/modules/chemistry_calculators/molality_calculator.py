"""Molality calculations from solute amount or mass and solvent mass.

Molality is amount of solute per mass of solvent (not solution):
m = n_solute / mass_solvent_kg.
"""
from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Literal

from .molecular_weight import FormulaParseError, calculate_molecular_weight

MolalityBasis = Literal["amount", "mass"]
_AMOUNT_TO_MOLES = {"umol": 1e-6, "mmol": 1e-3, "mol": 1.0}
_MASS_TO_GRAMS = {"mg": 1e-3, "g": 1.0, "kg": 1e3}
_SOLVENT_MASS_TO_KG = {"mg": 1e-6, "g": 1e-3, "kg": 1.0}


class MolalityInputError(FormulaParseError):
    """Raised when molality inputs or supported units are invalid."""


@dataclass(frozen=True)
class MolalityResult:
    """Auditable molality result with explicit solvent-mass basis."""
    basis: str
    formula: str | None
    input_quantity: float
    input_unit: str
    solvent_mass: float
    solvent_mass_unit: str
    amount_mol: float
    molality_mol_kg: float
    molality_mmol_kg: float
    molar_mass_g_mol: float | None
    calculation_steps: tuple[str, ...]
    source: str
    notes: tuple[str, ...]


def calculate_molality(
    basis: MolalityBasis,
    quantity: float,
    unit: str,
    solvent_mass: float,
    solvent_mass_unit: str,
    formula: str | None = None,
) -> MolalityResult:
    """Calculate m = n_solute / mass_solvent(kg)."""
    for name, raw in (("Solute quantity", quantity), ("Solvent mass", solvent_mass)):
        if isinstance(raw, bool) or not isinstance(raw, (int, float)):
            raise MolalityInputError(f"{name} must be a numeric value.")
        if not math.isfinite(float(raw)) or float(raw) <= 0:
            raise MolalityInputError(f"{name} must be a positive finite number.")

    value, solvent_value = float(quantity), float(solvent_mass)
    if solvent_mass_unit not in _SOLVENT_MASS_TO_KG:
        raise MolalityInputError("Solvent mass unit must be mg, g, or kg.")
    solvent_kg = solvent_value * _SOLVENT_MASS_TO_KG[solvent_mass_unit]
    if not math.isfinite(solvent_kg) or solvent_kg <= 0:
        raise MolalityInputError("Converted solvent mass is outside the supported numeric range.")

    steps: list[str] = []
    molar_mass: float | None = None
    clean_formula: str | None = None

    if basis == "amount":
        if unit not in _AMOUNT_TO_MOLES:
            raise MolalityInputError("For amount-based input, choose umol, mmol, or mol.")
        if formula is not None and formula.strip():
            raise MolalityInputError("Do not enter a chemical formula for amount-based input.")
        amount_mol = value * _AMOUNT_TO_MOLES[unit]
        source = "SI amount-of-substance units; m = n_solute / mass_solvent"
        steps.append(f"Convert solute amount: {value:g} {unit} = {amount_mol:.12g} mol")
    elif basis == "mass":
        if unit not in _MASS_TO_GRAMS:
            raise MolalityInputError("For mass-based input, choose mg, g, or kg.")
        if not formula or not formula.strip():
            raise MolalityInputError("Enter the solute chemical formula for mass-to-moles conversion.")
        mw = calculate_molecular_weight(formula)
        molar_mass, clean_formula = mw.molar_mass_g_mol, mw.formula
        mass_g = value * _MASS_TO_GRAMS[unit]
        if not math.isfinite(mass_g) or mass_g <= 0:
            raise MolalityInputError("Converted solute mass is outside the supported numeric range.")
        amount_mol = mass_g / molar_mass
        steps.extend([
            f"Convert solute mass: {value:g} {unit} = {mass_g:.12g} g",
            f"Molar mass of {clean_formula}: {molar_mass:.9g} g/mol",
            f"Amount: n = m/M = {mass_g:.12g} g / {molar_mass:.9g} g/mol = {amount_mol:.12g} mol",
        ])
        source = "ChemVerse molecular-weight engine (RDKit periodic-table atomic weights)"
    else:
        raise MolalityInputError("Choose amount-based or mass-based input.")

    if not math.isfinite(amount_mol) or amount_mol <= 0:
        raise MolalityInputError("Calculated amount of solute is outside the supported numeric range.")

    molality = amount_mol / solvent_kg
    mmolality = molality * 1000
    if not all(math.isfinite(x) and x > 0 for x in (molality, mmolality)):
        raise MolalityInputError("Calculated molality is outside the supported numeric range.")

    steps.extend([
        f"Convert solvent mass: {solvent_value:g} {solvent_mass_unit} = {solvent_kg:.12g} kg",
        f"Molality: m = n_solute / mass_solvent = {amount_mol:.12g} mol / {solvent_kg:.12g} kg = {molality:.12g} mol/kg",
    ])
    notes = [
        "Use the mass of the solvent alone, not the total mass of the solution.",
        "The calculation assumes the stated solute amount is present in the solvent; it does not model dissolution limits, reaction, dissociation, or precipitation.",
        "No significant-figure rounding rule is applied; displayed precision is a presentation choice.",
    ]
    if basis == "mass":
        notes.append("Mass-based results inherit the representative atomic-weight and supported-formula limitations of the molecular-weight calculator.")

    return MolalityResult(
        basis=basis, formula=clean_formula, input_quantity=value, input_unit=unit,
        solvent_mass=solvent_value, solvent_mass_unit=solvent_mass_unit,
        amount_mol=amount_mol, molality_mol_kg=molality,
        molality_mmol_kg=mmolality, molar_mass_g_mol=molar_mass,
        calculation_steps=tuple(steps), source=source, notes=tuple(notes),
    )
