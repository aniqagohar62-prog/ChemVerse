"""Balanced-equation limiting and excess reagent calculations.

Only balanced equations containing neutral formulas supported by the shared
molecular-weight parser are accepted. The module does not balance equations.
"""
from __future__ import annotations

from dataclasses import dataclass
import math
import re
from typing import Literal

from .molecular_weight import FormulaParseError, calculate_molecular_weight, parse_formula


class StoichiometryInputError(ValueError):
    """Raised for invalid equations or reactant quantities."""


@dataclass(frozen=True)
class ReactantAmount:
    formula: str
    quantity: float
    unit: str


@dataclass(frozen=True)
class ReactantResult:
    formula: str
    coefficient: int
    input_quantity: float
    input_unit: str
    amount_mol: float
    molar_mass_g_mol: float
    consumed_mol: float
    remaining_mol: float
    remaining_mass_g: float
    is_limiting: bool
    is_excess: bool


@dataclass(frozen=True)
class ProductResult:
    formula: str
    coefficient: int
    theoretical_amount_mol: float
    molar_mass_g_mol: float
    theoretical_mass_g: float


@dataclass(frozen=True)
class StoichiometryResult:
    mode: Literal["limiting_reagent", "excess_reagent"]
    balanced_equation: str
    limiting_reagents: tuple[str, ...]
    reaction_extent_mol: float
    reactants: tuple[ReactantResult, ...]
    products: tuple[ProductResult, ...]
    calculation_steps: tuple[str, ...]
    notes: tuple[str, ...]


_TERM = re.compile(r"^\s*(?:(\d+)\s*)?([A-Z].*?)\s*$")
_MAX_COEFFICIENT = 1_000_000
_MAX_TERMS = 10


def _parse_side(side: str) -> list[tuple[str, int, dict[str, int]]]:
    terms = [part.strip() for part in side.split("+")]
    if not terms or any(not part for part in terms) or len(terms) > _MAX_TERMS:
        raise StoichiometryInputError("Each side must contain 1 to 10 chemical species separated by '+'.")
    parsed = []
    seen = set()
    for term in terms:
        match = _TERM.fullmatch(term)
        if not match:
            raise StoichiometryInputError(f"Could not read equation term '{term}'. Use an optional integer coefficient followed by a neutral chemical formula.")
        coefficient = int(match.group(1) or "1")
        formula = match.group(2).strip()
        if coefficient < 1 or coefficient > _MAX_COEFFICIENT:
            raise StoichiometryInputError("Equation coefficients must be integers from 1 to 1,000,000.")
        key = re.sub(r"\s+", "", formula)
        if key in seen:
            raise StoichiometryInputError(f"Formula '{formula}' appears more than once on the same side; combine its coefficients.")
        seen.add(key)
        try:
            counts = parse_formula(formula)
        except FormulaParseError as exc:
            raise StoichiometryInputError(f"Invalid formula '{formula}': {exc}") from exc
        parsed.append((formula, coefficient, counts))
    return parsed


def _parse_equation(equation: str):
    if not isinstance(equation, str) or not equation.strip() or len(equation) > 2048:
        raise StoichiometryInputError("Enter a balanced chemical equation (maximum 2,048 characters).")
    normalized = equation.strip().replace("→", "->")
    if normalized.count("->") == 1:
        left, right = normalized.split("->")
    elif normalized.count("=") == 1 and "->" not in normalized:
        left, right = normalized.split("=")
    else:
        raise StoichiometryInputError("Use exactly one reaction arrow '->' (or '='), for example: 2H2 + O2 -> 2H2O.")
    reactants = _parse_side(left)
    products = _parse_side(right)
    atom_balance: dict[str, int] = {}
    for sign, side in ((1, reactants), (-1, products)):
        for _, coefficient, counts in side:
            for element, count in counts.items():
                atom_balance[element] = atom_balance.get(element, 0) + sign * coefficient * count
    unbalanced = {element: difference for element, difference in atom_balance.items() if difference != 0}
    if unbalanced:
        details = ", ".join(f"{element}: {difference:+d}" for element, difference in sorted(unbalanced.items()))
        raise StoichiometryInputError(f"The equation is not balanced (reactant-side minus product-side atom counts: {details}). Balance it before calculating.")
    canonical = " + ".join((f"{coef} " if coef != 1 else "") + formula for formula, coef, _ in reactants)
    canonical += " -> "
    canonical += " + ".join((f"{coef} " if coef != 1 else "") + formula for formula, coef, _ in products)
    return reactants, products, canonical


def calculate_reagent_stoichiometry(
    equation: str,
    reactant_amounts: list[ReactantAmount],
    mode: Literal["limiting_reagent", "excess_reagent"],
) -> StoichiometryResult:
    if mode not in ("limiting_reagent", "excess_reagent"):
        raise StoichiometryInputError("Unsupported stoichiometry calculation mode.")
    equation_reactants, equation_products, canonical = _parse_equation(equation)
    if not isinstance(reactant_amounts, list) or len(reactant_amounts) != len(equation_reactants):
        raise StoichiometryInputError("Provide exactly one amount for every reactant in the balanced equation, and no amounts for products.")
    supplied: dict[str, ReactantAmount] = {}
    for item in reactant_amounts:
        if not isinstance(item, ReactantAmount):
            raise StoichiometryInputError("Each reactant amount must include formula, quantity, and unit.")
        key = re.sub(r"\s+", "", item.formula) if isinstance(item.formula, str) else ""
        if key in supplied:
            raise StoichiometryInputError(f"Reactant '{item.formula}' was entered more than once.")
        supplied[key] = item
    expected_keys = {re.sub(r"\s+", "", formula) for formula, _, _ in equation_reactants}
    if set(supplied) != expected_keys:
        raise StoichiometryInputError("Reactant formula entries must match every reactant formula in the equation exactly (case-sensitive).")

    normalized = []
    extents = []
    for formula, coefficient, _ in equation_reactants:
        item = supplied[re.sub(r"\s+", "", formula)]
        if isinstance(item.quantity, bool) or not isinstance(item.quantity, (int, float)) or not math.isfinite(item.quantity) or item.quantity <= 0:
            raise StoichiometryInputError(f"Amount for {formula} must be a positive finite number.")
        try:
            mw = calculate_molecular_weight(formula).molar_mass_g_mol
        except FormulaParseError as exc:
            raise StoichiometryInputError(str(exc)) from exc
        if item.unit == "mol":
            amount_mol = float(item.quantity)
        elif item.unit == "mmol":
            amount_mol = float(item.quantity) / 1000.0
        elif item.unit == "g":
            amount_mol = float(item.quantity) / mw
        elif item.unit == "mg":
            amount_mol = float(item.quantity) / 1000.0 / mw
        else:
            raise StoichiometryInputError("Reactant amount units must be mol, mmol, g, or mg.")
        if not math.isfinite(amount_mol) or amount_mol <= 0:
            raise StoichiometryInputError(f"Converted mole amount for {formula} is outside the supported numeric range.")
        normalized.append((formula, coefficient, item, amount_mol, mw))
        extents.append(amount_mol / coefficient)

    extent = min(extents)
    if not math.isfinite(extent) or extent <= 0:
        raise StoichiometryInputError("Reaction extent is outside the supported numeric range.")
    limiting_indices = [i for i, value in enumerate(extents) if math.isclose(value, extent, rel_tol=1e-12, abs_tol=0.0)]
    limiting = tuple(normalized[i][0] for i in limiting_indices)

    reactant_results = []
    for index, (formula, coefficient, item, amount_mol, mw) in enumerate(normalized):
        consumed = min(amount_mol, extent * coefficient)
        remaining = max(0.0, amount_mol - consumed)
        remaining_mass = remaining * mw
        if not math.isfinite(remaining_mass):
            raise StoichiometryInputError(f"Remaining mass for {formula} exceeds the supported numeric range.")
        reactant_results.append(ReactantResult(
            formula=formula, coefficient=coefficient, input_quantity=float(item.quantity),
            input_unit=item.unit, amount_mol=amount_mol, molar_mass_g_mol=mw,
            consumed_mol=consumed, remaining_mol=remaining, remaining_mass_g=remaining_mass,
            is_limiting=index in limiting_indices, is_excess=remaining > amount_mol * 1e-12,
        ))

    product_results = []
    for formula, coefficient, _ in equation_products:
        amount = extent * coefficient
        mw = calculate_molecular_weight(formula).molar_mass_g_mol
        mass = amount * mw
        if not all(math.isfinite(value) for value in (amount, mass)):
            raise StoichiometryInputError("A theoretical product quantity exceeds the supported numeric range.")
        product_results.append(ProductResult(formula, coefficient, amount, mw, mass))

    steps = [
        f"Validated that the supplied equation is atom-balanced: {canonical}.",
        "Converted each entered reactant quantity to moles using its formula molar mass where a mass unit was supplied.",
    ]
    for formula, coefficient, _, amount_mol, _ in normalized:
        steps.append(f"{formula}: available amount / stoichiometric coefficient = {amount_mol:.12g} mol / {coefficient} = {amount_mol / coefficient:.12g} mol reaction extent.")
    steps.append(f"The smallest available-moles-to-coefficient ratio is {extent:.12g} mol reaction extent; limiting reagent(s): {', '.join(limiting)}.")
    for item in reactant_results:
        steps.append(f"{item.formula}: consumed {item.consumed_mol:.12g} mol; remaining {item.remaining_mol:.12g} mol.")
    for item in product_results:
        steps.append(f"Theoretical {item.formula}: {item.theoretical_amount_mol:.12g} mol ({item.theoretical_mass_g:.12g} g).")

    notes = (
        "Enter a correctly balanced equation; ChemVerse validates atom balance but does not balance the equation automatically.",
        "Only neutral formulas supported by the ChemVerse molecular-weight parser are accepted. Ionic charges, redox half-reactions, solvates beyond supported hydrate notation, and phase/speciation effects are not modeled.",
        "Reactant inputs must include exactly one quantity for every reactant in the equation; quantities may be entered in mol, mmol, g, or mg.",
        "The calculation assumes the stated reaction proceeds according to the equation with complete consumption of the limiting reagent and no side reactions, incomplete conversion, or product loss.",
        "Theoretical product quantities are stoichiometric maxima, not measured experimental yields. Actual yield requires experimental data.",
        "Mass conversions use the shared RDKit representative atomic weights and inherit its supported-element and atomic-weight limitations.",
    )
    return StoichiometryResult(mode, canonical, limiting, extent, tuple(reactant_results), tuple(product_results), tuple(steps), notes)


def calculate_limiting_reagent(equation: str, reactant_amounts: list[ReactantAmount]) -> StoichiometryResult:
    return calculate_reagent_stoichiometry(equation, reactant_amounts, "limiting_reagent")


def calculate_excess_reagent(equation: str, reactant_amounts: list[ReactantAmount]) -> StoichiometryResult:
    return calculate_reagent_stoichiometry(equation, reactant_amounts, "excess_reagent")
