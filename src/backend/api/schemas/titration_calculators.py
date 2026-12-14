"""Pydantic schemas for the ChemVerse titration category."""
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field


class _Strict(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")


class AcidBaseTitrationRequest(_Strict):
    analyte_concentration: float = Field(gt=0, allow_inf_nan=False)
    analyte_concentration_unit: Literal["M", "mM", "uM"] = "M"
    analyte_volume: float = Field(gt=0, allow_inf_nan=False)
    analyte_volume_unit: Literal["L", "mL", "uL"] = "mL"
    titrant_concentration: float = Field(gt=0, allow_inf_nan=False)
    titrant_concentration_unit: Literal["M", "mM", "uM"] = "M"
    analyte_equivalence_factor: float = Field(default=1, gt=0, allow_inf_nan=False)
    titrant_equivalence_factor: float = Field(default=1, gt=0, allow_inf_nan=False)
    titrant_added_volume: float | None = Field(default=None, gt=0, allow_inf_nan=False)
    titrant_added_volume_unit: Literal["L", "mL", "uL"] = "mL"


class TitrationMolarityRequest(_Strict):
    amount: float = Field(gt=0, allow_inf_nan=False)
    amount_unit: Literal["mol", "mmol", "umol"] = "mol"
    solution_volume: float = Field(gt=0, allow_inf_nan=False)
    volume_unit: Literal["L", "mL", "uL"] = "L"


class TitrationNormalityRequest(_Strict):
    molarity: float = Field(gt=0, allow_inf_nan=False)
    molarity_unit: Literal["M", "mM", "uM"] = "M"
    n_factor: float = Field(gt=0, allow_inf_nan=False)


class EquivalentWeightRequest(_Strict):
    molar_mass: float | None = Field(default=None, gt=0, allow_inf_nan=False)
    formula: str | None = Field(default=None, min_length=1, max_length=256)
    n_factor: float = Field(gt=0, allow_inf_nan=False)


class TitrationEndpointRequest(_Strict):
    analyte_concentration: float = Field(gt=0, allow_inf_nan=False)
    analyte_concentration_unit: Literal["M", "mM", "uM"] = "M"
    analyte_volume: float = Field(gt=0, allow_inf_nan=False)
    analyte_volume_unit: Literal["L", "mL", "uL"] = "mL"
    titrant_concentration: float = Field(gt=0, allow_inf_nan=False)
    titrant_concentration_unit: Literal["M", "mM", "uM"] = "M"
    analyte_equivalence_factor: float = Field(default=1, gt=0, allow_inf_nan=False)
    titrant_equivalence_factor: float = Field(default=1, gt=0, allow_inf_nan=False)
    endpoint_volume: float = Field(gt=0, allow_inf_nan=False)
    endpoint_volume_unit: Literal["L", "mL", "uL"] = "mL"


class UnknownConcentrationRequest(_Strict):
    titrant_concentration: float = Field(gt=0, allow_inf_nan=False)
    titrant_concentration_unit: Literal["M", "mM", "uM"] = "M"
    titrant_volume: float = Field(gt=0, allow_inf_nan=False)
    titrant_volume_unit: Literal["L", "mL", "uL"] = "mL"
    analyte_volume: float = Field(gt=0, allow_inf_nan=False)
    analyte_volume_unit: Literal["L", "mL", "uL"] = "mL"
    analyte_equivalence_factor: float = Field(default=1, gt=0, allow_inf_nan=False)
    titrant_equivalence_factor: float = Field(default=1, gt=0, allow_inf_nan=False)


class TitrationCurveRequest(_Strict):
    curve_type: Literal["strong_acid_strong_base", "weak_acid_strong_base"]
    analyte_concentration: float = Field(gt=0, allow_inf_nan=False)
    analyte_concentration_unit: Literal["M", "mM", "uM"] = "M"
    analyte_volume: float = Field(gt=0, allow_inf_nan=False)
    analyte_volume_unit: Literal["L", "mL", "uL"] = "mL"
    titrant_concentration: float = Field(gt=0, allow_inf_nan=False)
    titrant_concentration_unit: Literal["M", "mM", "uM"] = "M"
    ka: float = Field(default=1.8e-5, gt=0, allow_inf_nan=False)
    points: int = Field(default=81, ge=21, le=301)


class TitrationResponse(BaseModel):
    result: dict
    calculation_steps: list[str]
    notes: list[str]
