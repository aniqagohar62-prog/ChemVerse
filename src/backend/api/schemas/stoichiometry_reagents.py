"""Pydantic schemas for limiting- and excess-reagent calculations."""
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class ReactantAmountInput(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    formula: str = Field(min_length=1, max_length=256)
    quantity: float = Field(gt=0, allow_inf_nan=False)
    unit: Literal["mol", "mmol", "g", "mg"]


class ReagentStoichiometryRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    equation: str = Field(min_length=3, max_length=2048)
    reactant_amounts: list[ReactantAmountInput] = Field(min_length=2, max_length=10)


class ReactantStoichiometryOutput(BaseModel):
    formula: str
    coefficient: int
    input_quantity: float
    input_unit: str
    amount_mol: float
    molar_mass_g_mol: float
    consumed_mol: float
    remaining_mol: float
    remaining_mass_g: float
    is_limiting: bool
    is_excess: bool


class ProductStoichiometryOutput(BaseModel):
    formula: str
    coefficient: int
    theoretical_amount_mol: float
    molar_mass_g_mol: float
    theoretical_mass_g: float


class ReagentStoichiometryResponse(BaseModel):
    mode: str
    balanced_equation: str
    limiting_reagents: list[str]
    reaction_extent_mol: float
    reactants: list[ReactantStoichiometryOutput]
    products: list[ProductStoichiometryOutput]
    calculation_steps: list[str]
    notes: list[str]
