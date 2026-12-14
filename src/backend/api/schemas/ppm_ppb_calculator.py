"""Pydantic schemas for ppm/ppb concentration calculations."""
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field


class PpmPpbRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    basis: Literal["mass_fraction", "mass_volume"]
    solute_mass: float = Field(gt=0, allow_inf_nan=False)
    solute_mass_unit: Literal["ng", "ug", "mg", "g"]
    sample_quantity: float = Field(gt=0, allow_inf_nan=False)
    sample_unit: Literal["mg", "g", "kg", "mL", "L"]


class PpmPpbResponse(BaseModel):
    basis: str
    solute_mass: float
    solute_mass_unit: str
    sample_quantity: float
    sample_unit: str
    solute_mass_mg: float
    sample_normalized: float
    normalized_sample_unit: str
    ppm: float | None
    ppb: float | None
    concentration_mg_l: float | None
    concentration_ug_l: float | None
    calculation_steps: list[str]
    notes: list[str]
