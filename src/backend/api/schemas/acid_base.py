"""Pydantic schemas for concentration-based pH and pOH calculations."""
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class AcidBaseRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    concentration: float = Field(gt=0, allow_inf_nan=False)
    unit: Literal["M", "mM", "uM", "nM"] = "M"


class AcidBaseResponse(BaseModel):
    kind: Literal["ph", "poh"]
    input_concentration: float
    input_unit: str
    ion_concentration_mol_l: float
    calculated_value: float
    calculation_steps: list[str]
    notes: list[str]
