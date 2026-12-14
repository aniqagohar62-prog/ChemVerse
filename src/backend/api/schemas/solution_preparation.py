"""Pydantic schemas for solution preparation calculations."""
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class SolutionPreparationRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    mode: Literal["solid", "dilution"]
    target_concentration: float = Field(gt=0, allow_inf_nan=False)
    target_concentration_unit: Literal["M", "mM", "uM"]
    final_volume: float = Field(gt=0, allow_inf_nan=False)
    final_volume_unit: Literal["mL", "L"]
    formula: str | None = Field(default=None, min_length=1, max_length=256)
    stock_concentration: float | None = Field(default=None, gt=0, allow_inf_nan=False)
    stock_concentration_unit: Literal["M", "mM", "uM"] | None = None


class SolutionPreparationResponse(BaseModel):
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
    calculation_steps: list[str]
    notes: list[str]
