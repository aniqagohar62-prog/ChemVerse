"""Mole-fraction calculation for finite multicomponent mixtures."""
from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Sequence


class MoleFractionInputError(ValueError):
    """Raised when mixture components or amounts are invalid."""


_AMOUNT_TO_MOL = {"mol": 1.0, "mmol": 1e-3, "umol": 1e-6}


@dataclass(frozen=True)
class MoleFractionComponent:
    name: str
    amount: float
    unit: str


@dataclass(frozen=True)
class MoleFractionComponentResult:
    name: str
    input_amount: float
    input_unit: str
    amount_mol: float
    mole_fraction: float


@dataclass(frozen=True)
class MoleFractionResult:
    components: tuple[MoleFractionComponentResult, ...]
    total_amount_mol: float
    fraction_sum: float
    calculation_steps: tuple[str, ...]
    notes: tuple[str, ...]


def calculate_mole_fractions(
    components: Sequence[MoleFractionComponent],
) -> MoleFractionResult:
    """Calculate x_i = n_i / sum(n_j) for every supplied mixture component."""
    if isinstance(components, (str, bytes)) or not isinstance(components, Sequence):
        raise MoleFractionInputError("Provide a list of mixture components.")
    if not 2 <= len(components) <= 20:
        raise MoleFractionInputError("Enter between 2 and 20 mixture components.")

    prepared: list[tuple[str, float, str, float]] = []
    seen_names: set[str] = set()
    for index, component in enumerate(components, start=1):
        if not isinstance(component, MoleFractionComponent):
            raise MoleFractionInputError(f"Component {index} has an invalid structure.")
        if not isinstance(component.name, str) or not component.name.strip():
            raise MoleFractionInputError(f"Component {index} must have a name.")
        name = component.name.strip()
        if len(name) > 80:
            raise MoleFractionInputError(f"Component {index} name must be 80 characters or fewer.")
        normalized_name = name.casefold()
        if normalized_name in seen_names:
            raise MoleFractionInputError("Component names must be unique.")
        seen_names.add(normalized_name)
        if isinstance(component.amount, bool) or not isinstance(component.amount, (int, float)):
            raise MoleFractionInputError(f"Amount for {name} must be numeric.")
        amount = float(component.amount)
        if not math.isfinite(amount) or amount <= 0:
            raise MoleFractionInputError(f"Amount for {name} must be positive and finite.")
        if component.unit not in _AMOUNT_TO_MOL:
            raise MoleFractionInputError(f"Unsupported amount unit for {name}; use mol, mmol, or umol.")
        amount_mol = amount * _AMOUNT_TO_MOL[component.unit]
        if not math.isfinite(amount_mol) or amount_mol <= 0:
            raise MoleFractionInputError(f"Converted amount for {name} is outside the supported numeric range.")
        prepared.append((name, amount, component.unit, amount_mol))

    total = math.fsum(item[3] for item in prepared)
    if not math.isfinite(total) or total <= 0:
        raise MoleFractionInputError("Total amount of substance is outside the supported numeric range.")

    results = tuple(
        MoleFractionComponentResult(
            name=name, input_amount=amount, input_unit=unit,
            amount_mol=amount_mol, mole_fraction=amount_mol / total,
        )
        for name, amount, unit, amount_mol in prepared
    )
    fraction_sum = math.fsum(item.mole_fraction for item in results)
    steps = [
        f"Convert each component amount to moles using the exact unit scale: mol = input amount × unit factor.",
        "Total amount = " + " + ".join(f"{item.amount_mol:.12g} mol ({item.name})" for item in results) + f" = {total:.12g} mol.",
    ]
    steps.extend(
        f"x({item.name}) = n({item.name}) / n(total) = {item.amount_mol:.12g} / {total:.12g} = {item.mole_fraction:.12g}"
        for item in results
    )
    steps.append(f"Check: sum of mole fractions = {fraction_sum:.12g} (expected 1 within numerical precision).")
    notes = (
        "Enter every component present in the mixture; the mole fractions are normalized to the total of the supplied components.",
        "Amounts must refer to the same mixture sample and compatible amount-of-substance units.",
        "This calculation does not infer composition from mass, density, chemical formula, or reaction stoichiometry.",
        "No significant-figure rounding policy is applied.",
    )
    return MoleFractionResult(
        components=results, total_amount_mol=total, fraction_sum=fraction_sum,
        calculation_steps=tuple(steps), notes=notes,
    )
