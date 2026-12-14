"""Pydantic schemas for multicomponent mole-fraction calculations."""
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field


class MoleFractionComponentRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    name: str = Field(min_length=1, max_length=80)
    amount: float = Field(gt=0, allow_inf_nan=False)
    unit: Literal["mol", "mmol", "umol"]


class MoleFractionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    components: list[MoleFractionComponentRequest] = Field(min_length=2, max_length=20)


class MoleFractionComponentResponse(BaseModel):
    name: str
    input_amount: float
    input_unit: str
    amount_mol: float
    mole_fraction: float


class MoleFractionResponse(BaseModel):
    components: list[MoleFractionComponentResponse]
    total_amount_mol: float
    fraction_sum: float
    calculation_steps: list[str]
    notes: list[str]
