"""Mass-to-mass stoichiometry for a single known reactant mass."""
from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Literal

from .molecular_weight import calculate_molecular_weight
from .stoichiometry_reagents import StoichiometryInputError, _parse_equation


@dataclass(frozen=True)
class MassStoichiometrySpecies:
    formula: str
    coefficient: int
    amount_mol: float
    molar_mass_g_mol: float
    mass_g: float


@dataclass(frozen=True)
class MassToMassResult:
    balanced_equation: str
    basis_reactant: str
    input_mass: float
    input_mass_unit: str
    input_mass_g: float
    input_amount_mol: float
    reaction_extent_mol: float
    reactants: tuple[MassStoichiometrySpecies, ...]
    products: tuple[MassStoichiometrySpecies, ...]
    calculation_steps: tuple[str, ...]
    notes: tuple[str, ...]


_MASS_TO_G: dict[str, float] = {"mg": 1e-3, "g": 1.0, "kg": 1e3}


def calculate_mass_to_mass_stoichiometry(
    equation: str,
    basis_reactant: str,
    input_mass: float,
    input_mass_unit: Literal["mg", "g", "kg"],
) -> MassToMassResult:
    """Calculate stoichiometric masses from one known reactant mass.

    Assumes all other reactants are available in the exact stoichiometric
    quantities required by the balanced equation; this is not a limiting-
    reagent calculation.
    """
    equation_reactants, equation_products, canonical = _parse_equation(equation)
    if not isinstance(basis_reactant, str) or not basis_reactant.strip():
        raise StoichiometryInputError("Select a reactant formula from the reactant side of the equation.")
    matches = [
        item for item in equation_reactants
        if item[0].replace(" ", "") == basis_reactant.strip().replace(" ", "")
    ]
    if len(matches) != 1:
        raise StoichiometryInputError("The basis reactant must match exactly one formula on the reactant side of the balanced equation.")
    if isinstance(input_mass, bool) or not isinstance(input_mass, (int, float)) or not math.isfinite(input_mass) or input_mass <= 0:
        raise StoichiometryInputError("Known reactant mass must be a positive finite number.")
    if input_mass_unit not in _MASS_TO_G:
        raise StoichiometryInputError("Mass units must be mg, g, or kg.")

    basis_formula, basis_coefficient, _ = matches[0]
    input_mass_g = float(input_mass) * _MASS_TO_G[input_mass_unit]
    basis_molar_mass = calculate_molecular_weight(basis_formula).molar_mass_g_mol
    input_amount_mol = input_mass_g / basis_molar_mass
    extent = input_amount_mol / basis_coefficient
    if not all(math.isfinite(v) and v > 0 for v in (input_mass_g, input_amount_mol, extent)):
        raise StoichiometryInputError("Converted mass or reaction extent is outside the supported numeric range.")

    def build_species(items: list[tuple[str, int, dict[str, int]]]) -> tuple[MassStoichiometrySpecies, ...]:
        output = []
        for formula, coefficient, _ in items:
            amount = extent * coefficient
            mw = calculate_molecular_weight(formula).molar_mass_g_mol
            mass = amount * mw
            if not all(math.isfinite(v) and v > 0 for v in (amount, mw, mass)):
                raise StoichiometryInputError(f"Calculated mass for {formula} is outside the supported numeric range.")
            output.append(MassStoichiometrySpecies(formula, coefficient, amount, mw, mass))
        return tuple(output)

    reactants = build_species(equation_reactants)
    products = build_species(equation_products)
    steps = [
        f"Validated that the supplied equation is atom-balanced: {canonical}.",
        f"Converted {input_mass:.12g} {input_mass_unit} {basis_formula} to {input_mass_g:.12g} g.",
        f"Calculated molar mass of {basis_formula}: {basis_molar_mass:.12g} g/mol.",
        f"Converted known reactant mass to amount: n = m / M = {input_mass_g:.12g} / {basis_molar_mass:.12g} = {input_amount_mol:.12g} mol.",
        f"Calculated reaction extent: n / coefficient = {input_amount_mol:.12g} / {basis_coefficient} = {extent:.12g} mol.",
    ]
    for item in reactants:
        steps.append(
            f"Required {item.formula}: {extent:.12g} mol × coefficient {item.coefficient} = "
            f"{item.amount_mol:.12g} mol; mass = n × M = {item.mass_g:.12g} g."
        )
    for item in products:
        steps.append(
            f"Theoretical {item.formula}: {extent:.12g} mol × coefficient {item.coefficient} = "
            f"{item.amount_mol:.12g} mol; mass = n × M = {item.mass_g:.12g} g."
        )

    notes = (
        "Enter one known mass for a reactant on the left side of the balanced equation; the other values are calculated from stoichiometric coefficients.",
        "This is a mass-to-mass stoichiometry calculation, not a limiting-reagent analysis. It assumes every other reactant is available in the exact required stoichiometric amount.",
        "The equation must already be balanced. ChemVerse verifies atom balance but does not balance the equation in this calculator.",
        "Calculated product masses are theoretical stoichiometric amounts; actual experimental yield, side reactions, incomplete conversion, and material losses are not modeled.",
        "Only neutral formulas supported by the shared ChemVerse formula parser are accepted; ionic charges and redox half-reactions are unsupported.",
        "Molar masses use the shared RDKit representative atomic weights and inherit its supported-element and atomic-weight limitations.",
    )
    return MassToMassResult(
        canonical, basis_formula, float(input_mass), input_mass_unit, input_mass_g,
        input_amount_mol, extent, reactants, products, tuple(steps), notes,
    )
