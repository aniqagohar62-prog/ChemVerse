"""Request/response schemas for strong and weak acid/base calculators."""
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class StrongAcidBaseRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    kind: Literal["strong_acid", "strong_base"]
    concentration: float = Field(gt=0, allow_inf_nan=False)
    unit: Literal["M", "mM", "uM", "nM"] = "M"
    equivalents_per_formula_unit: float = Field(default=1.0, gt=0, allow_inf_nan=False)


class WeakAcidBaseRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    kind: Literal["weak_acid", "weak_base"]
    concentration: float = Field(gt=0, allow_inf_nan=False)
    equilibrium_constant: float = Field(gt=0, allow_inf_nan=False)
    unit: Literal["M", "mM", "uM", "nM"] = "M"


class AcidBaseAdvancedResponse(BaseModel):
    kind: Literal["strong_acid", "strong_base", "weak_acid", "weak_base"]
    analytical_concentration_mol_l: float
    equilibrium_constant: float | None = None
    equivalents_per_formula_unit: float | None = None
    ion_concentration_mol_l: float
    undissociated_concentration_mol_l: float | None = None
    calculated_value: float
    calculated_label: Literal["pH", "pOH"]
    dissociation_fraction: float | None = None
    calculation_steps: list[str]
    notes: list[str]
