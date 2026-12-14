"""Pydantic schemas for the mole calculator API."""
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class MoleCalculatorRequest(BaseModel):
    """Input for a supported mole, mass, or particle conversion."""

    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    mode: Literal[
        "mass_to_moles",
        "moles_to_mass",
        "particles_to_moles",
        "moles_to_particles",
    ]
    quantity: float = Field(gt=0, allow_inf_nan=False)
    unit: Literal["mg", "g", "kg", "umol", "mmol", "mol", "particles"]
    formula: str | None = Field(default=None, min_length=1, max_length=256)


class MoleCalculatorResponse(BaseModel):
    """Transparent result with units, calculation steps, and provenance."""

    mode: str
    formula: str | None
    input_quantity: float
    input_unit: str
    result_quantity: float
    result_unit: str
    molar_mass_g_mol: float | None
    calculation_steps: list[str]
    constant_source: str
    notes: list[str]
