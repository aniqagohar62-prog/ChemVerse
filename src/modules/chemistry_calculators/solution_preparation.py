"""Solution preparation calculations for solid solutes and stock dilution."""
from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Literal

from .molecular_weight import FormulaParseError, calculate_molecular_weight

PreparationMode = Literal["solid", "dilution"]
_CONCENTRATION_TO_MOL_L = {"M": 1.0, "mM": 1e-3, "uM": 1e-6}
_VOLUME_TO_L = {"mL": 1e-3, "L": 1.0}


@dataclass(frozen=True)
class SolutionPreparationResult:
    mode: str
    formula: str | None
    target_concentration: float
    target_concentration_unit: str
    final_volume: float
    final_volume_unit: str
    target_concentration_mol_l: float
    final_volume_l: float
    required_amount_mol: float
    molar_mass_g_mol: float | None
    required_mass_g: float | None
    stock_concentration: float | None
    stock_concentration_unit: str | None
    stock_concentration_mol_l: float | None
    stock_aliquot_l: float | None
    stock_aliquot_ml: float | None
    estimated_diluent_volume_l: float | None
    calculation_steps: tuple[str, ...]
    notes: tuple[str, ...]


def _positive_finite(value: object, label: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise FormulaParseError(f"{label} must be numeric.")
    number = float(value)
    if not math.isfinite(number) or number <= 0:
        raise FormulaParseError(f"{label} must be positive and finite.")
    return number


def calculate_solution_preparation(
    *,
    mode: PreparationMode,
    target_concentration: float,
    target_concentration_unit: str,
    final_volume: float,
    final_volume_unit: str,
    formula: str | None = None,
    stock_concentration: float | None = None,
    stock_concentration_unit: str | None = None,
) -> SolutionPreparationResult:
    """Calculate solid solute mass or stock aliquot for a target molarity."""
    target = _positive_finite(target_concentration, "Target concentration")
    volume = _positive_finite(final_volume, "Final solution volume")
    if target_concentration_unit not in _CONCENTRATION_TO_MOL_L:
        raise FormulaParseError("Concentration unit must be M, mM, or uM.")
    if final_volume_unit not in _VOLUME_TO_L:
        raise FormulaParseError("Final volume unit must be mL or L.")

    target_mol_l = target * _CONCENTRATION_TO_MOL_L[target_concentration_unit]
    final_l = volume * _VOLUME_TO_L[final_volume_unit]
    amount_mol = target_mol_l * final_l
    if not all(math.isfinite(x) and x > 0 for x in (target_mol_l, final_l, amount_mol)):
        raise FormulaParseError("Target amount is outside the supported numeric range.")

    steps = [
        f"Convert target concentration: {target:g} {target_concentration_unit} = {target_mol_l:.12g} mol/L.",
        f"Convert final solution volume: {volume:g} {final_volume_unit} = {final_l:.12g} L.",
        f"Required amount: n = c × V = {target_mol_l:.12g} mol/L × {final_l:.12g} L = {amount_mol:.12g} mol.",
    ]
    notes = [
        "The specified volume is the final total solution volume. Dissolve or mix first, then make up to this final volume.",
        "Assumes the stated solute concentration represents the intended chemical species; purity, hydration state, assay, and reaction stoichiometry are not automatically corrected.",
        "No significant-figure rounding policy is applied.",
    ]

    if mode == "solid":
        if stock_concentration is not None or stock_concentration_unit is not None:
            raise FormulaParseError("Do not provide stock-solution fields when preparing from a solid solute.")
        if not formula or not formula.strip():
            raise FormulaParseError("Enter the chemical formula of the solid solute.")
        molecular_weight = calculate_molecular_weight(formula)
        mass_g = amount_mol * molecular_weight.molar_mass_g_mol
        if not math.isfinite(mass_g) or mass_g <= 0:
            raise FormulaParseError("Required solute mass is outside the supported numeric range.")
        steps.extend([
            f"Molar mass of {molecular_weight.formula}: {molecular_weight.molar_mass_g_mol:.9g} g/mol.",
            f"Required solute mass: m = n × M = {amount_mol:.12g} mol × {molecular_weight.molar_mass_g_mol:.9g} g/mol = {mass_g:.12g} g.",
            f"Weigh {mass_g:.12g} g of {molecular_weight.formula}, dissolve in a suitable portion of solvent, and make up to {volume:g} {final_volume_unit} final solution volume.",
        ])
        notes.append("Mass-based preparation uses the ChemVerse molecular-weight engine and inherits its representative atomic-weight and supported-formula limitations.")
        return SolutionPreparationResult(
            mode=mode, formula=molecular_weight.formula,
            target_concentration=target, target_concentration_unit=target_concentration_unit,
            final_volume=volume, final_volume_unit=final_volume_unit,
            target_concentration_mol_l=target_mol_l, final_volume_l=final_l,
            required_amount_mol=amount_mol, molar_mass_g_mol=molecular_weight.molar_mass_g_mol,
            required_mass_g=mass_g, stock_concentration=None, stock_concentration_unit=None,
            stock_concentration_mol_l=None, stock_aliquot_l=None, stock_aliquot_ml=None,
            estimated_diluent_volume_l=None, calculation_steps=tuple(steps), notes=tuple(notes),
        )

    if mode == "dilution":
        if formula is not None and formula.strip():
            raise FormulaParseError("Do not provide a chemical formula when preparing by stock dilution.")
        if stock_concentration is None or stock_concentration_unit is None:
            raise FormulaParseError("Enter the stock-solution concentration and its unit.")
        stock = _positive_finite(stock_concentration, "Stock concentration")
        if stock_concentration_unit not in _CONCENTRATION_TO_MOL_L:
            raise FormulaParseError("Stock concentration unit must be M, mM, or uM.")
        stock_mol_l = stock * _CONCENTRATION_TO_MOL_L[stock_concentration_unit]
        if not math.isfinite(stock_mol_l) or stock_mol_l <= 0:
            raise FormulaParseError("Converted stock concentration is outside the supported numeric range.")
        if stock_mol_l < target_mol_l:
            raise FormulaParseError("Stock concentration must be greater than or equal to the target concentration.")
        aliquot_l = amount_mol / stock_mol_l
        diluent_l = final_l - aliquot_l
        if not math.isfinite(aliquot_l) or aliquot_l <= 0 or not math.isfinite(diluent_l) or diluent_l < 0:
            raise FormulaParseError("Calculated stock aliquot is outside the supported numeric range.")
        steps.extend([
            f"Convert stock concentration: {stock:g} {stock_concentration_unit} = {stock_mol_l:.12g} mol/L.",
            f"Use C₁V₁ = C₂V₂: V₁ = (C₂ × V₂) / C₁ = ({target_mol_l:.12g} × {final_l:.12g}) / {stock_mol_l:.12g} = {aliquot_l:.12g} L ({aliquot_l * 1000:.12g} mL).",
            f"Measure {aliquot_l * 1000:.12g} mL stock solution and add compatible solvent to reach {volume:g} {final_volume_unit} final volume. Ideal volume difference = {diluent_l * 1000:.12g} mL.",
        ])
        notes.extend([
            "The calculated diluent volume is an ideal volume difference. In practice, transfer the stock aliquot and make up to the final mark; do not assume liquid volumes are perfectly additive.",
            "Assumes the stock and target refer to the same conserved solute species, with no reaction, precipitation, adsorption, or loss.",
        ])
        return SolutionPreparationResult(
            mode=mode, formula=None,
            target_concentration=target, target_concentration_unit=target_concentration_unit,
            final_volume=volume, final_volume_unit=final_volume_unit,
            target_concentration_mol_l=target_mol_l, final_volume_l=final_l,
            required_amount_mol=amount_mol, molar_mass_g_mol=None, required_mass_g=None,
            stock_concentration=stock, stock_concentration_unit=stock_concentration_unit,
            stock_concentration_mol_l=stock_mol_l, stock_aliquot_l=aliquot_l,
            stock_aliquot_ml=aliquot_l * 1000, estimated_diluent_volume_l=diluent_l,
            calculation_steps=tuple(steps), notes=tuple(notes),
        )

    raise FormulaParseError("Choose solid preparation or stock dilution.")
