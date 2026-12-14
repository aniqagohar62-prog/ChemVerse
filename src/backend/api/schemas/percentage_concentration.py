"""Pydantic request and response schemas for percentage concentration."""
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field


class PercentageConcentrationRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    concentration_type: Literal["w_w", "w_v", "v_v"]
    solute_quantity: float = Field(gt=0, allow_inf_nan=False)
    solute_unit: Literal["mg", "g", "kg", "uL", "mL", "L"]
    solution_quantity: float = Field(gt=0, allow_inf_nan=False)
    solution_unit: Literal["mg", "g", "kg", "mL", "L"]


class PercentageConcentrationResponse(BaseModel):
    concentration_type: str
    percentage: float
    solute_quantity: float
    solute_unit: str
    solution_quantity: float
    solution_unit: str
    solute_normalized: float
    solution_normalized: float
    normalized_unit: str
    calculation_steps: list[str]
    notes: list[str]
