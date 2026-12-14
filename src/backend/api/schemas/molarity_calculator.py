"""Pydantic schemas for the molarity calculator API."""
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class MolarityRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    basis: Literal["amount", "mass"]
    quantity: float = Field(gt=0, allow_inf_nan=False)
    unit: Literal["mg", "g", "kg", "umol", "mmol", "mol"]
    volume: float = Field(gt=0, allow_inf_nan=False)
    volume_unit: Literal["mL", "L"]
    formula: str | None = Field(default=None, min_length=1, max_length=256)


class MolarityResponse(BaseModel):
    basis: str
    formula: str | None
    input_quantity: float
    input_unit: str
    volume: float
    volume_unit: str
    amount_mol: float
    concentration_mol_l: float
    concentration_mmol_l: float
    molar_mass_g_mol: float | None
    calculation_steps: list[str]
    source: str
    notes: list[str]
