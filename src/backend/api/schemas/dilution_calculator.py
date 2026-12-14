"""Pydantic request and response schemas for dilution calculations."""
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class DilutionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    solve_for: Literal["c1", "v1", "c2", "v2"]
    c1: float | None = Field(default=None, gt=0, allow_inf_nan=False)
    v1: float | None = Field(default=None, gt=0, allow_inf_nan=False)
    c2: float | None = Field(default=None, gt=0, allow_inf_nan=False)
    v2: float | None = Field(default=None, gt=0, allow_inf_nan=False)
    concentration_unit: Literal["M", "mM", "uM", "nM"] = "M"
    volume_unit: Literal["L", "mL", "uL"] = "mL"


class DilutionResponse(BaseModel):
    solve_for: str
    solved_value: float
    solved_unit: str
    c1_mol_l: float
    v1_l: float
    c2_mol_l: float
    v2_l: float
    dilution_factor: float
    solvent_volume_l: float
    calculation_steps: list[str]
    notes: list[str]
