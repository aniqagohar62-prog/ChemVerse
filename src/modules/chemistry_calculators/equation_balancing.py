"""Exact integer balancing for neutral chemical equations."""
from __future__ import annotations

from fractions import Fraction
import math
import re
from functools import reduce

from .molecular_weight import FormulaParseError, parse_formula
from .stoichiometry_reagents import StoichiometryInputError, _parse_side

_MAX_TERMS = 10
_MAX_COEFFICIENT = 1_000_000


def _lcm(a: int, b: int) -> int:
    return abs(a * b) // math.gcd(a, b) if a and b else 0


def _null_vector(matrix: list[list[int]]) -> list[Fraction]:
    if not matrix or not matrix[0]:
        raise StoichiometryInputError("Equation does not contain enough chemical species.")
    rows = [[Fraction(value) for value in row] for row in matrix]
    row_count, col_count = len(rows), len(rows[0])
    pivot_columns: list[int] = []
    pivot_row = 0
    for col in range(col_count):
        pivot = next((r for r in range(pivot_row, row_count) if rows[r][col] != 0), None)
        if pivot is None:
            continue
        rows[pivot_row], rows[pivot] = rows[pivot], rows[pivot_row]
        pivot_value = rows[pivot_row][col]
        rows[pivot_row] = [value / pivot_value for value in rows[pivot_row]]
        for r in range(row_count):
            if r != pivot_row and rows[r][col] != 0:
                factor = rows[r][col]
                rows[r] = [a - factor * b for a, b in zip(rows[r], rows[pivot_row])]
        pivot_columns.append(col)
        pivot_row += 1
        if pivot_row == row_count:
            break
    free_columns = [col for col in range(col_count) if col not in pivot_columns]
    if len(free_columns) != 1:
        raise StoichiometryInputError("This equation has no unique one-dimensional balancing solution. Check the species; simultaneous or under-specified reactions are not supported.")
    free_col = free_columns[0]
    vector = [Fraction(0) for _ in range(col_count)]
    vector[free_col] = Fraction(1)
    for r, pivot_col in reversed(list(enumerate(pivot_columns))):
        vector[pivot_col] = -sum(rows[r][c] * vector[c] for c in free_columns)
    if all(value == 0 for value in vector):
        raise StoichiometryInputError("No non-zero balancing solution was found.")
    if all(value < 0 for value in vector):
        vector = [-value for value in vector]
    if any(value <= 0 for value in vector):
        raise StoichiometryInputError("No solution with strictly positive coefficients exists for the supplied species.")
    denominator = reduce(_lcm, (value.denominator for value in vector), 1)
    integers = [int(value * denominator) for value in vector]
    divisor = reduce(math.gcd, integers)
    integers = [value // divisor for value in integers]
    if any(value > _MAX_COEFFICIENT for value in integers):
        raise StoichiometryInputError("Balanced coefficients exceed the supported maximum of 1,000,000.")
    return [Fraction(value) for value in integers]


def balance_chemical_equation(equation: str) -> dict:
    if not isinstance(equation, str) or not equation.strip() or len(equation) > 2048:
        raise StoichiometryInputError("Enter an unbalanced chemical equation (maximum 2,048 characters).")
    normalized = equation.strip().replace("→", "->")
    if normalized.count("->") == 1:
        left, right = normalized.split("->")
    elif normalized.count("=") == 1 and "->" not in normalized:
        left, right = normalized.split("=")
    else:
        raise StoichiometryInputError("Use exactly one reaction arrow '->' (or '='), for example: H2 + O2 -> H2O.")
    reactants = _parse_side(left)
    products = _parse_side(right)
    # Existing coefficients are treated as starting multipliers and replaced by the minimal balanced set.
    species = reactants + products
    if len(species) > _MAX_TERMS:
        raise StoichiometryInputError("A maximum of 10 total chemical species is supported.")
    elements = sorted({element for _, _, counts in species for element in counts})
    matrix = []
    for element in elements:
        matrix.append([
            (counts.get(element, 0) if index < len(reactants) else -counts.get(element, 0))
            for index, (_, _, counts) in enumerate(species)
        ])
    coefficients = _null_vector(matrix)
    reactant_results = [
        {"formula": formula, "coefficient": int(coefficients[i])}
        for i, (formula, _, _) in enumerate(reactants)
    ]
    product_results = [
        {"formula": formula, "coefficient": int(coefficients[len(reactants) + i])}
        for i, (formula, _, _) in enumerate(products)
    ]
    balanced = " + ".join((f"{item['coefficient']} " if item["coefficient"] != 1 else "") + item["formula"] for item in reactant_results)
    balanced += " -> "
    balanced += " + ".join((f"{item['coefficient']} " if item["coefficient"] != 1 else "") + item["formula"] for item in product_results)
    atom_counts = {}
    for element in elements:
        left_count = sum(item["coefficient"] * counts.get(element, 0) for item, (_, _, counts) in zip(reactant_results, reactants))
        right_count = sum(item["coefficient"] * counts.get(element, 0) for item, (_, _, counts) in zip(product_results, products))
        atom_counts[element] = {"reactants": left_count, "products": right_count}
        if left_count != right_count:
            raise StoichiometryInputError("Internal balance verification failed; no result was returned.")
    return {
        "original_equation": equation.strip(),
        "balanced_equation": balanced,
        "reactants": reactant_results,
        "products": product_results,
        "atom_counts": atom_counts,
        "calculation_steps": [
            "Parsed each neutral chemical formula and counted its atoms.",
            "Constructed an element-conservation matrix with reactants positive and products negative.",
            "Solved the homogeneous linear system using exact rational arithmetic.",
            "Converted the unique positive solution to the smallest whole-number coefficient set.",
            "Verified that every element has identical atom counts on both sides.",
        ],
        "notes": [
            "Only neutral formulas supported by the ChemVerse molecular-weight parser are accepted; ionic charges and redox half-reactions are not supported.",
            "The equation must specify all reactant and product species correctly. The tool determines coefficients only; it does not predict reaction products.",
            "A unique one-dimensional positive solution is required. Ambiguous or under-specified reaction networks are rejected.",
            "Coefficients are reduced to the smallest positive whole-number ratio; physical states and reaction conditions are not inferred.",
        ],
    }
