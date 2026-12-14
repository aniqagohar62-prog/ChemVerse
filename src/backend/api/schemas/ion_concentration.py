"""Pydantic schemas for deriving ion concentrations from pH and pOH."""
from pydantic import BaseModel, ConfigDict, Field


class IonConcentrationRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    value: float = Field(allow_inf_nan=False)


class IonConcentrationResponse(BaseModel):
    kind: str
    input_value: float
    calculated_value: float
    concentration_mol_l: float
    concentration_mmol_l: float
    concentration_umol_l: float
    concentration_nmol_l: float
    calculation_steps: list[str]
    notes: list[str]
