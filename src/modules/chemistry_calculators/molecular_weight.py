"""Molecular-weight / molar-mass calculation from a chemical formula.

Formula syntax supported:
- Element symbols with optional integer subscripts: H2O, C6H12O6
- Nested parenthetical groups: Ca(OH)2, (NH4)2SO4
- Hydrate components separated by '.' or '·': CuSO4·5H2O

This module deliberately does not interpret charges, isotope labels, or dot
notation for radicals. Atomic weights are supplied by RDKit's periodic table.
"""
from __future__ import annotations

from dataclasses import dataclass
import math
import re
from typing import Dict

from rdkit import rdBase
from rdkit.Chem.rdchem import GetPeriodicTable


class FormulaParseError(ValueError):
    """Raised when a chemical formula is malformed or unsupported."""


class UnsupportedElementError(FormulaParseError):
    """Raised when an element has no standard atomic weight for this tool."""


# CIAAW's current standard-atomic-weight table has values for these elements.
# Elements without a standard atomic weight (for example Tc and Pm) are omitted.
_SUPPORTED_ATOMIC_NUMBERS = (set(range(1, 84)) - {43, 61}) | {90, 91, 92}
_MAX_FORMULA_LENGTH = 256
_MAX_COUNT = 1_000_000
_PERIODIC_TABLE = GetPeriodicTable()
_VALID_ELEMENT_SYMBOLS = {
    _PERIODIC_TABLE.GetElementSymbol(atomic_number)
    for atomic_number in range(1, 119)
}


@dataclass(frozen=True)
class MolecularWeightResult:
    """Transparent result for a formula-based molar-mass calculation."""

    formula: str
    element_counts: Dict[str, int]
    atomic_weight_contributions: Dict[str, float]
    molar_mass_g_mol: float
    unit: str
    calculation_steps: tuple[str, ...]
    atomic_weight_source: str
    notes: tuple[str, ...]


class _FormulaParser:
    def __init__(self, formula: str) -> None:
        if not isinstance(formula, str):
            raise FormulaParseError("Formula must be provided as text.")
        self.original = formula
        self.formula = re.sub(r"\s+", "", formula)
        if not self.formula:
            raise FormulaParseError("Enter a chemical formula.")
        if len(self.formula) > _MAX_FORMULA_LENGTH:
            raise FormulaParseError(
                f"Formula is too long; maximum length is {_MAX_FORMULA_LENGTH} characters."
            )

    def parse(self) -> Dict[str, int]:
        total: Dict[str, int] = {}
        components = re.split(r"[·.]", self.formula)
        if any(not component for component in components):
            raise FormulaParseError("Hydrate separators must have a formula on both sides.")

        for component_index, component in enumerate(components):
            leading_multiplier, position = self._read_number(component, 0)
            if position > 0 and component_index == 0:
                raise FormulaParseError(
                    "A leading coefficient is only valid after a hydrate separator."
                )
            if position == 0:
                leading_multiplier = 1
            if leading_multiplier > _MAX_COUNT:
                raise FormulaParseError("Formula multiplier is too large.")
            component_counts, end = self._parse_sequence(component, position)
            if end != len(component):
                raise FormulaParseError(f"Unexpected character at position {end + 1}.")
            if not component_counts:
                raise FormulaParseError("Each formula component must contain an element.")
            self._merge(total, component_counts, leading_multiplier)

        return dict(sorted(total.items(), key=lambda item: _PERIODIC_TABLE.GetAtomicNumber(item[0])))

    def _parse_sequence(self, text: str, position: int) -> tuple[Dict[str, int], int]:
        counts: Dict[str, int] = {}
        while position < len(text):
            character = text[position]

            if character == ")":
                raise FormulaParseError("Unmatched closing parenthesis.")

            if character == "(":
                nested, position = self._parse_group(text, position + 1)
                multiplier, position = self._read_number(text, position)
                self._merge(counts, nested, multiplier)
                continue

            if character.isupper():
                symbol = character
                position += 1
                if position < len(text) and text[position].islower():
                    symbol += text[position]
                    position += 1

                if symbol not in _VALID_ELEMENT_SYMBOLS:
                    raise FormulaParseError(f"'{symbol}' is not a valid element symbol.")
                atomic_number = _PERIODIC_TABLE.GetAtomicNumber(symbol)
                if atomic_number not in _SUPPORTED_ATOMIC_NUMBERS:
                    raise UnsupportedElementError(
                        f"{symbol} has no standard atomic weight supported by this calculator."
                    )

                number, position = self._read_number(text, position)
                counts[symbol] = counts.get(symbol, 0) + number
                if counts[symbol] > _MAX_COUNT:
                    raise FormulaParseError("Element count is too large.")
                continue

            raise FormulaParseError(
                f"Unexpected character '{character}' at position {position + 1}."
            )

        return counts, position

    def _parse_group(self, text: str, position: int) -> tuple[Dict[str, int], int]:
        nested: Dict[str, int] = {}
        while position < len(text):
            character = text[position]
            if character == ")":
                if not nested:
                    raise FormulaParseError("Empty parentheses are not allowed.")
                return nested, position + 1

            if character == "(":
                child, position = self._parse_group(text, position + 1)
                multiplier, position = self._read_number(text, position)
                self._merge(nested, child, multiplier)
                continue

            if character.isupper():
                symbol = character
                position += 1
                if position < len(text) and text[position].islower():
                    symbol += text[position]
                    position += 1
                if symbol not in _VALID_ELEMENT_SYMBOLS:
                    raise FormulaParseError(f"'{symbol}' is not a valid element symbol.")
                atomic_number = _PERIODIC_TABLE.GetAtomicNumber(symbol)
                if atomic_number not in _SUPPORTED_ATOMIC_NUMBERS:
                    raise UnsupportedElementError(
                        f"{symbol} has no standard atomic weight supported by this calculator."
                    )
                number, position = self._read_number(text, position)
                nested[symbol] = nested.get(symbol, 0) + number
                if nested[symbol] > _MAX_COUNT:
                    raise FormulaParseError("Element count is too large.")
                continue

            raise FormulaParseError(
                f"Unexpected character '{character}' inside parentheses at position {position + 1}."
            )

        raise FormulaParseError("Missing closing parenthesis.")

    @staticmethod
    def _read_number(text: str, position: int) -> tuple[int, int]:
        start = position
        while position < len(text) and text[position].isdigit():
            position += 1
        if start == position:
            return 1, position
        number = int(text[start:position])
        if number < 1 or number > _MAX_COUNT:
            raise FormulaParseError(f"Subscript or multiplier must be between 1 and {_MAX_COUNT}.")
        return number, position

    @staticmethod
    def _merge(target: Dict[str, int], source: Dict[str, int], multiplier: int) -> None:
        for symbol, count in source.items():
            target[symbol] = target.get(symbol, 0) + count * multiplier
            if target[symbol] > _MAX_COUNT:
                raise FormulaParseError("Total element count is too large.")


def parse_formula(formula: str) -> Dict[str, int]:
    """Parse a supported chemical formula into element counts."""
    return _FormulaParser(formula).parse()


def calculate_molecular_weight(formula: str) -> MolecularWeightResult:
    """Calculate molar mass in g/mol from a supported chemical formula.

    The calculation sums each element's representative atomic weight multiplied
    by its stoichiometric count. RDKit's built-in periodic table supplies the
    numerical atomic weights; see the returned source and notes for context.
    """
    counts = parse_formula(formula)
    contributions: Dict[str, float] = {}
    steps = []

    for symbol, count in counts.items():
        atomic_number = _PERIODIC_TABLE.GetAtomicNumber(symbol)
        atomic_weight = float(_PERIODIC_TABLE.GetAtomicWeight(atomic_number))
        if not math.isfinite(atomic_weight) or atomic_weight <= 0:
            raise UnsupportedElementError(
                f"No usable representative atomic weight is available for {symbol}."
            )
        contribution = count * atomic_weight
        contributions[symbol] = contribution
        steps.append(
            f"{symbol}: {count} × {atomic_weight:.6f} = {contribution:.6f} g/mol"
        )

    molar_mass = math.fsum(contributions.values())
    if not math.isfinite(molar_mass) or molar_mass <= 0:
        raise FormulaParseError("The calculated molar mass is not a valid positive finite value.")

    clean_formula = re.sub(r"\s+", "", formula)
    return MolecularWeightResult(
        formula=clean_formula,
        element_counts=counts,
        atomic_weight_contributions=contributions,
        molar_mass_g_mol=molar_mass,
        unit="g/mol",
        calculation_steps=tuple(steps) + (f"Total molar mass = {molar_mass:.6f} g/mol",),
        atomic_weight_source=f"RDKit periodic table (RDKit {rdBase.rdkitVersion})",
        notes=(
            "Representative atomic weights are used; natural isotopic composition can cause small sample-specific differences.",
            "Charged formulas and isotope-labelled formulas are not supported.",
            "The reported value is rounded for display by the user interface; this engine retains full floating-point precision.",
        ),
    )
