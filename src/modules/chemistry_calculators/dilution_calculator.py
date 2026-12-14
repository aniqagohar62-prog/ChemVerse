"""Dilution calculations using conservation of solute: C1*V1 = C2*V2."""
from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Literal

SolveFor = Literal["c1", "v1", "c2", "v2"]
_CONCENTRATION_TO_M = {"M": 1.0, "mM": 1e-3, "uM": 1e-6, "nM": 1e-9}
_VOLUME_TO_L = {"L": 1.0, "mL": 1e-3, "uL": 1e-6}


class DilutionInputError(ValueError):
    """Raised when dilution inputs or calculated conditions are invalid."""


@dataclass(frozen=True)
class DilutionResult:
    solve_for: str
    solved_value: float
    solved_unit: str
    c1_mol_l: float
    v1_l: float
    c2_mol_l: float
    v2_l: float
    dilution_factor: float
    solvent_volume_l: float
    calculation_steps: tuple[str, ...]
    notes: tuple[str, ...]


def calculate_dilution(
    solve_for: SolveFor,
    c1: float | None,
    v1: float | None,
    c2: float | None,
    v2: float | None,
    concentration_unit: str = "M",
    volume_unit: str = "mL",
) -> DilutionResult:
    """Solve one missing dilution variable; other three must be positive.

    C1 and C2 share the selected concentration unit; V1 and V2 share the
    selected volume unit. Returned canonical values use mol/L and litres.
    """
    if solve_for not in ("c1", "v1", "c2", "v2"):
        raise DilutionInputError("Choose one unknown: C1, V1, C2, or V2.")
    if concentration_unit not in _CONCENTRATION_TO_M:
        raise DilutionInputError("Concentration unit must be M, mM, uM, or nM.")
    if volume_unit not in _VOLUME_TO_L:
        raise DilutionInputError("Volume unit must be L, mL, or uL.")

    raw = {"c1": c1, "v1": v1, "c2": c2, "v2": v2}
    if [key for key, value in raw.items() if value is None] != [solve_for]:
        raise DilutionInputError("Leave only the selected unknown blank and enter the other three values.")
    for key, value in raw.items():
        if key == solve_for:
            continue
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise DilutionInputError(f"{key.upper()} must be a numeric value.")
        if not math.isfinite(float(value)) or float(value) <= 0:
            raise DilutionInputError(f"{key.upper()} must be positive and finite.")

    c_factor = _CONCENTRATION_TO_M[concentration_unit]
    v_factor = _VOLUME_TO_L[volume_unit]
    c1_m = float(c1) * c_factor if c1 is not None else None
    c2_m = float(c2) * c_factor if c2 is not None else None
    v1_l = float(v1) * v_factor if v1 is not None else None
    v2_l = float(v2) * v_factor if v2 is not None else None
    canonical_inputs = (c1_m, c2_m, v1_l, v2_l)
    if any(value is not None and (not math.isfinite(value) or value <= 0) for value in canonical_inputs):
        raise DilutionInputError("A unit conversion produced a value outside the supported numeric range.")
    steps: list[str] = []
    for label, original, normalized, source_unit, target_unit in (
        ("C1", c1, c1_m, concentration_unit, "mol/L"),
        ("V1", v1, v1_l, volume_unit, "L"),
        ("C2", c2, c2_m, concentration_unit, "mol/L"),
        ("V2", v2, v2_l, volume_unit, "L"),
    ):
        if original is not None and normalized is not None:
            steps.append(f"Convert {label}: {float(original):.12g} {source_unit} = {normalized:.12g} {target_unit}")

    if solve_for == "c1":
        assert v1_l is not None and c2_m is not None and v2_l is not None
        c1_m = c2_m * v2_l / v1_l
        steps.append(f"C1 = (C2 × V2) / V1 = ({c2_m:.12g} mol/L × {v2_l:.12g} L) / {v1_l:.12g} L = {c1_m:.12g} mol/L")
    elif solve_for == "v1":
        assert c1_m is not None and c2_m is not None and v2_l is not None
        v1_l = c2_m * v2_l / c1_m
        steps.append(f"V1 = (C2 × V2) / C1 = ({c2_m:.12g} mol/L × {v2_l:.12g} L) / {c1_m:.12g} mol/L = {v1_l:.12g} L")
    elif solve_for == "c2":
        assert c1_m is not None and v1_l is not None and v2_l is not None
        c2_m = c1_m * v1_l / v2_l
        steps.append(f"C2 = (C1 × V1) / V2 = ({c1_m:.12g} mol/L × {v1_l:.12g} L) / {v2_l:.12g} L = {c2_m:.12g} mol/L")
    else:
        assert c1_m is not None and v1_l is not None and c2_m is not None
        v2_l = c1_m * v1_l / c2_m
        steps.append(f"V2 = (C1 × V1) / C2 = ({c1_m:.12g} mol/L × {v1_l:.12g} L) / {c2_m:.12g} mol/L = {v2_l:.12g} L")

    assert c1_m is not None and c2_m is not None and v1_l is not None and v2_l is not None
    calculated = {"C1": c1_m, "V1": v1_l, "C2": c2_m, "V2": v2_l}
    if not all(math.isfinite(x) and x > 0 for x in calculated.values()):
        raise DilutionInputError("The calculated value is outside the supported numeric range.")
    if c1_m < c2_m:
        raise DilutionInputError("For a dilution, the initial concentration C1 must be greater than or equal to the final concentration C2.")
    if v1_l > v2_l:
        raise DilutionInputError("For a dilution, the final solution volume V2 must be greater than or equal to the initial aliquot volume V1.")

    factor = c1_m / c2_m
    solvent_l = v2_l - v1_l
    if not math.isfinite(factor):
        raise DilutionInputError("The dilution factor is outside the supported numeric range.")
    steps.extend([
        f"Dilution factor = C1 / C2 = {c1_m:.12g} / {c2_m:.12g} = {factor:.12g}",
        f"Solvent to add = V2 − V1 = {v2_l:.12g} L − {v1_l:.12g} L = {solvent_l:.12g} L",
    ])
    if solve_for in ("c1", "c2"):
        solved_value = calculated[solve_for.upper()] / c_factor
        solved_unit = concentration_unit
    else:
        solved_value = calculated[solve_for.upper()] / v_factor
        solved_unit = volume_unit
    if not math.isfinite(solved_value) or solved_value <= 0:
        raise DilutionInputError("The calculated value cannot be represented in the selected unit.")
    notes = (
        "C1V1 = C2V2 assumes the same solute is conserved during dilution, with no reaction, precipitation, adsorption, or solute loss.",
        "V2 is the final total solution volume, not the volume of solvent added. Solvent volume is estimated as V2 − V1.",
        "This ideal dilution calculation does not account for non-additive volume effects, temperature, activity, or solution non-ideality.",
    )
    return DilutionResult(
        solve_for=solve_for, solved_value=solved_value, solved_unit=solved_unit,
        c1_mol_l=c1_m, v1_l=v1_l, c2_mol_l=c2_m, v2_l=v2_l,
        dilution_factor=factor, solvent_volume_l=solvent_l,
        calculation_steps=tuple(steps), notes=notes,
    )
