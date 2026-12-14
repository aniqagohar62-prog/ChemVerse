"""Pydantic request and response schemas for molality calculations."""
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class MolalityRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    basis: Literal["amount", "mass"]
    quantity: float = Field(gt=0, allow_inf_nan=False)
    unit: Literal["mg", "g", "kg", "umol", "mmol", "mol"]
    solvent_mass: float = Field(gt=0, allow_inf_nan=False)
    solvent_mass_unit: Literal["mg", "g", "kg"]
    formula: str | None = Field(default=None, min_length=1, max_length=256)


class MolalityResponse(BaseModel):
    basis: str
    formula: str | None
    input_quantity: float
    input_unit: str
    solvent_mass: float
    solvent_mass_unit: str
    amount_mol: float
    molality_mol_kg: float
    molality_mmol_kg: float
    molar_mass_g_mol: float | None
    calculation_steps: list[str]
    source: str
    notes: list[str]
