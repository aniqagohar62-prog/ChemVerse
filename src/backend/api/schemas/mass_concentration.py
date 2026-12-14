"""Pydantic schemas for mass-concentration calculations."""
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class MassConcentrationRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    solute_mass: float = Field(gt=0, allow_inf_nan=False)
    solute_mass_unit: Literal["ng", "ug", "mg", "g", "kg"]
    solution_volume: float = Field(gt=0, allow_inf_nan=False)
    solution_volume_unit: Literal["uL", "mL", "L"]


class MassConcentrationResponse(BaseModel):
    solute_mass: float
    solute_mass_unit: str
    solution_volume: float
    solution_volume_unit: str
    solute_mass_g: float
    solution_volume_l: float
    concentration_g_l: float
    concentration_mg_l: float
    concentration_ug_l: float
    concentration_kg_m3: float
    concentration_mg_ml: float
    concentration_ug_ml: float
    concentration_g_ml: float
    calculation_steps: list[str]
    notes: list[str]
