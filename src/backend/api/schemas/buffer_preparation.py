"""API schemas for conjugate-pair buffer preparation."""
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class BufferPreparationRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    buffer_type: Literal["acidic", "basic"]
    target_ph: float = Field(allow_inf_nan=False)
    pka: float = Field(allow_inf_nan=False)
    total_concentration: float = Field(gt=0, allow_inf_nan=False)
    concentration_unit: Literal["M", "mM"] = "M"
    final_volume: float = Field(default=1.0, gt=0, allow_inf_nan=False)
    volume_unit: Literal["L", "mL"] = "L"
    acid_form_molar_mass: float | None = Field(default=None, gt=0, allow_inf_nan=False)
    base_form_molar_mass: float | None = Field(default=None, gt=0, allow_inf_nan=False)

    @model_validator(mode="after")
    def validate_molar_mass_pair(self):
        if (self.acid_form_molar_mass is None) != (self.base_form_molar_mass is None):
            raise ValueError("Provide both component molar masses or leave both blank.")
        return self


class BufferPreparationResponse(BaseModel):
    buffer_type: Literal["acidic", "basic"]
    target_ph: float
    pka: float
    total_concentration_mol_l: float
    final_volume_l: float
    conjugate_pair_ratio: float
    acid_form_concentration_mol_l: float
    base_form_concentration_mol_l: float
    acid_form_amount_mol: float
    base_form_amount_mol: float
    acid_form_molar_mass_g_mol: float | None
    base_form_molar_mass_g_mol: float | None
    acid_form_mass_g: float | None
    base_form_mass_g: float | None
    calculation_steps: list[str]
    preparation_instructions: list[str]
    notes: list[str]
