"""Mole, mass, and particle-count conversions with explicit units.

Mass conversions reuse the ChemVerse molecular-weight engine. Particle
conversions use the exact Avogadro constant defined by the SI.
"""
from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Literal

from .molecular_weight import FormulaParseError, calculate_molecular_weight

MoleMode = Literal[
    "mass_to_moles",
    "moles_to_mass",
    "particles_to_moles",
    "moles_to_particles",
]

AVOGADRO_CONSTANT = 6.02214076e23  # mol^-1, exact by SI definition

_MASS_TO_GRAMS = {"mg": 1e-3, "g": 1.0, "kg": 1e3}
_AMOUNT_TO_MOLES = {"umol": 1e-6, "mmol": 1e-3, "mol": 1.0}


@dataclass(frozen=True)
class MoleCalculationResult:
    """Auditable result for one mole/mass/particle conversion."""

    mode: str
    formula: str | None
    input_quantity: float
    input_unit: str
    result_quantity: float
    result_unit: str
    molar_mass_g_mol: float | None
    calculation_steps: tuple[str, ...]
    constant_source: str
    notes: tuple[str, ...]


def calculate_mole_conversion(
    mode: MoleMode,
    quantity: float,
    unit: str,
    formula: str | None = None,
) -> MoleCalculationResult:
    """Convert mass, amount of substance, or particle count.

    Modes:
    - mass_to_moles: mg/g/kg + chemical formula -> mol
    - moles_to_mass: umol/mmol/mol + chemical formula -> g
    - particles_to_moles: particles -> mol
    - moles_to_particles: umol/mmol/mol -> particles
    """
    if isinstance(quantity, bool) or not isinstance(quantity, (int, float)):
        raise FormulaParseError("Quantity must be a numeric value.")
    value = float(quantity)
    if not math.isfinite(value) or value <= 0:
        raise FormulaParseError("Quantity must be a positive finite number.")

    steps: list[str] = []
    molar_mass: float | None = None
    clean_formula: str | None = None

    if mode == "mass_to_moles":
        if unit not in _MASS_TO_GRAMS:
            raise FormulaParseError("For mass-to-moles, choose mg, g, or kg.")
        if not formula or not formula.strip():
            raise FormulaParseError("Enter a chemical formula to obtain its molar mass.")
        mw = calculate_molecular_weight(formula)
        molar_mass = mw.molar_mass_g_mol
        clean_formula = mw.formula
        mass_g = value * _MASS_TO_GRAMS[unit]
        amount_mol = mass_g / molar_mass
        steps.extend([
            f"Convert mass: {value:g} {unit} = {mass_g:.12g} g",
            f"Molar mass of {clean_formula}: {molar_mass:.9g} g/mol",
            f"Amount: n = m / M = {mass_g:.12g} g / {molar_mass:.9g} g/mol = {amount_mol:.12g} mol",
        ])
        result_quantity, result_unit = amount_mol, "mol"

    elif mode == "moles_to_mass":
        if unit not in _AMOUNT_TO_MOLES:
            raise FormulaParseError("For moles-to-mass, choose umol, mmol, or mol.")
        if not formula or not formula.strip():
            raise FormulaParseError("Enter a chemical formula to obtain its molar mass.")
        mw = calculate_molecular_weight(formula)
        molar_mass = mw.molar_mass_g_mol
        clean_formula = mw.formula
        amount_mol = value * _AMOUNT_TO_MOLES[unit]
        mass_g = amount_mol * molar_mass
        steps.extend([
            f"Convert amount: {value:g} {unit} = {amount_mol:.12g} mol",
            f"Molar mass of {clean_formula}: {molar_mass:.9g} g/mol",
            f"Mass: m = n × M = {amount_mol:.12g} mol × {molar_mass:.9g} g/mol = {mass_g:.12g} g",
        ])
        result_quantity, result_unit = mass_g, "g"

    elif mode == "particles_to_moles":
        if unit != "particles":
            raise FormulaParseError("For particles-to-moles, the unit must be particles.")
        if not value.is_integer():
            raise FormulaParseError("The number of particles must be a whole number.")
        amount_mol = value / AVOGADRO_CONSTANT
        steps.extend([
            f"Avogadro constant: {AVOGADRO_CONSTANT:.8g} mol⁻¹ (exact SI-defined value)",
            f"Amount: n = N / Nₐ = {value:.12g} particles / {AVOGADRO_CONSTANT:.8g} mol⁻¹ = {amount_mol:.12g} mol",
        ])
        result_quantity, result_unit = amount_mol, "mol"

    elif mode == "moles_to_particles":
        if unit not in _AMOUNT_TO_MOLES:
            raise FormulaParseError("For moles-to-particles, choose umol, mmol, or mol.")
        amount_mol = value * _AMOUNT_TO_MOLES[unit]
        particles = amount_mol * AVOGADRO_CONSTANT
        steps.extend([
            f"Convert amount: {value:g} {unit} = {amount_mol:.12g} mol",
            f"Avogadro constant: {AVOGADRO_CONSTANT:.8g} mol⁻¹ (exact SI-defined value)",
            f"Number of entities: N = n × Nₐ = {amount_mol:.12g} mol × {AVOGADRO_CONSTANT:.8g} mol⁻¹ = {particles:.12g}",
        ])
        result_quantity, result_unit = particles, "particles"

    else:
        raise FormulaParseError("Choose a supported mole-calculation operation.")

    if not math.isfinite(result_quantity) or result_quantity <= 0:
        raise FormulaParseError("The calculated result is outside the supported numeric range.")

    notes = [
        "The calculation uses the supplied mass, amount, or entity count without applying a significant-figure rounding rule.",
        "Mass conversions use the representative atomic weights provided by the molecular-weight calculator.",
    ]
    if mode in ("particles_to_moles", "moles_to_particles"):
        notes = [
            "The Avogadro constant is exact in the SI: 6.02214076 × 10²³ mol⁻¹.",
            "The particle count refers to entities (for example, molecules, atoms, or formula units); select the entity appropriate to the substance.",
        ]

    return MoleCalculationResult(
        mode=mode,
        formula=clean_formula,
        input_quantity=value,
        input_unit=unit,
        result_quantity=result_quantity,
        result_unit=result_unit,
        molar_mass_g_mol=molar_mass,
        calculation_steps=tuple(steps),
        constant_source=(
            "SI-defined Avogadro constant (exact)"
            if mode in ("particles_to_moles", "moles_to_particles")
            else "ChemVerse molecular-weight engine; RDKit periodic-table atomic weights"
        ),
        notes=tuple(notes),
    )
