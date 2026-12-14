"""Pydantic request and response schemas for normality calculations."""
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field


class NormalityRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    basis: Literal["amount", "mass"]
    quantity: float = Field(gt=0, allow_inf_nan=False)
    unit: Literal["mg", "g", "kg", "umol", "mmol", "mol"]
    n_factor: float = Field(gt=0, allow_inf_nan=False)
    volume: float = Field(gt=0, allow_inf_nan=False)
    volume_unit: Literal["mL", "L"]
    formula: str | None = Field(default=None, min_length=1, max_length=256)


class NormalityResponse(BaseModel):
    basis: str
    formula: str | None
    input_quantity: float
    input_unit: str
    amount_mol: float
    n_factor: float
    volume: float
    volume_unit: str
    molar_mass_g_mol: float | None
    molarity_mol_l: float
    normality_eq_l: float
    normality_meq_l: float
    calculation_steps: list[str]
    source: str
    notes: list[str]
