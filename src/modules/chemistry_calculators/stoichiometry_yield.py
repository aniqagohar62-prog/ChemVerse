"""Theoretical and percentage yield calculations for balanced reactions."""
from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Literal

from .stoichiometry_reagents import ReactantAmount, StoichiometryInputError, calculate_limiting_reagent


@dataclass(frozen=True)
class YieldResult:
    mode: Literal["theoretical_yield", "percentage_yield"]
    balanced_equation: str
    product_formula: str
    limiting_reagents: tuple[str, ...]
    reaction_extent_mol: float
    theoretical_amount_mol: float
    theoretical_mass_g: float
    molar_mass_g_mol: float
    actual_quantity: float | None
    actual_unit: str | None
    actual_amount_mol: float | None
    percentage_yield: float | None
    calculation_steps: tuple[str, ...]
    notes: tuple[str, ...]


def _theoretical(equation: str, reactant_amounts: list[ReactantAmount], product_formula: str):
    result = calculate_limiting_reagent(equation, reactant_amounts)
    matches = [p for p in result.products if p.formula.replace(" ", "") == product_formula.replace(" ", "")]
    if len(matches) != 1:
        raise StoichiometryInputError("Select a product formula exactly as it appears on the product side of the balanced equation.")
    product = matches[0]
    if product.theoretical_amount_mol <= 0 or not math.isfinite(product.theoretical_amount_mol):
        raise StoichiometryInputError("Theoretical product amount is outside the supported numeric range.")
    return result, product


def calculate_theoretical_yield(
    equation: str, reactant_amounts: list[ReactantAmount], product_formula: str
) -> YieldResult:
    result, product = _theoretical(equation, reactant_amounts, product_formula)
    steps = (
        f"Validated balanced equation: {result.balanced_equation}.",
        "Converted all reactant quantities to moles.",
        f"Identified limiting reagent(s): {', '.join(result.limiting_reagents)}.",
        f"Calculated reaction extent: {result.reaction_extent_mol:.12g} mol.",
        f"Theoretical {product.formula} = reaction extent × product coefficient ({result.reaction_extent_mol:.12g} × {product.coefficient}) = {product.theoretical_amount_mol:.12g} mol.",
        f"Theoretical mass = product amount × molar mass = {product.theoretical_amount_mol:.12g} × {product.molar_mass_g_mol:.12g} = {product.theoretical_mass_g:.12g} g.",
    )
    notes = (
        "Theoretical yield is the stoichiometric maximum under the supplied reaction and reactant quantities; it is not an experimental yield.",
        "The equation must already be balanced. Only neutral formulas supported by the shared ChemVerse formula parser are accepted.",
        "Assumes complete consumption of the limiting reagent and no side reactions or product loss.",
        "Mass conversions inherit the shared RDKit representative atomic-weight limitations.",
    )
    return YieldResult("theoretical_yield", result.balanced_equation, product.formula,
        result.limiting_reagents, result.reaction_extent_mol, product.theoretical_amount_mol,
        product.theoretical_mass_g, product.molar_mass_g_mol, None, None, None, None, steps, notes)


def calculate_percentage_yield(
    equation: str,
    reactant_amounts: list[ReactantAmount],
    product_formula: str,
    actual_quantity: float,
    actual_unit: Literal["mol", "mmol", "g", "mg"],
) -> YieldResult:
    result, product = _theoretical(equation, reactant_amounts, product_formula)
    if isinstance(actual_quantity, bool) or not isinstance(actual_quantity, (int, float)) or not math.isfinite(actual_quantity) or actual_quantity <= 0:
        raise StoichiometryInputError("Actual product yield must be a positive finite number.")
    if actual_unit == "mol":
        actual_mol = float(actual_quantity)
    elif actual_unit == "mmol":
        actual_mol = float(actual_quantity) / 1000.0
    elif actual_unit == "g":
        actual_mol = float(actual_quantity) / product.molar_mass_g_mol
    elif actual_unit == "mg":
        actual_mol = float(actual_quantity) / 1000.0 / product.molar_mass_g_mol
    else:
        raise StoichiometryInputError("Actual product yield units must be mol, mmol, g, or mg.")
    if not math.isfinite(actual_mol) or actual_mol <= 0:
        raise StoichiometryInputError("Converted actual product amount is outside the supported numeric range.")
    percent = actual_mol / product.theoretical_amount_mol * 100.0
    if not math.isfinite(percent):
        raise StoichiometryInputError("Percentage yield exceeds the supported numeric range.")
    steps = (
        f"Validated balanced equation: {result.balanced_equation}.",
        "Calculated theoretical product from the limiting reagent and balanced stoichiometric coefficients.",
        f"Theoretical {product.formula}: {product.theoretical_amount_mol:.12g} mol ({product.theoretical_mass_g:.12g} g).",
        f"Converted actual product quantity {actual_quantity:.12g} {actual_unit} to {actual_mol:.12g} mol.",
        f"Percentage yield = (actual yield / theoretical yield) × 100 = ({actual_mol:.12g} / {product.theoretical_amount_mol:.12g}) × 100 = {percent:.12g}%.",
    )
    notes = (
        "Actual yield must refer to the same product chemical form and purity basis as the theoretical yield.",
        "A result above 100% is not clipped; it can indicate residual solvent, impurities, side products, or measurement/stoichiometry errors.",
        "The equation must already be balanced. Only neutral formulas supported by the shared ChemVerse formula parser are accepted.",
        "Theoretical yield assumes complete consumption of the limiting reagent and no side reactions or product loss.",
        "Mass conversions inherit the shared RDKit representative atomic-weight limitations.",
    )
    return YieldResult("percentage_yield", result.balanced_equation, product.formula,
        result.limiting_reagents, result.reaction_extent_mol, product.theoretical_amount_mol,
        product.theoretical_mass_g, product.molar_mass_g_mol, float(actual_quantity), actual_unit,
        actual_mol, percent, steps, notes)
