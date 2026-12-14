"""Request and response schemas for yield and equation balancing."""
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field

from .stoichiometry_reagents import ReactantAmountInput


class YieldRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    equation: str = Field(min_length=3, max_length=2048)
    reactant_amounts: list[ReactantAmountInput] = Field(min_length=2, max_length=10)
    product_formula: str = Field(min_length=1, max_length=256)
    actual_quantity: float | None = Field(default=None, gt=0, allow_inf_nan=False)
    actual_unit: Literal["mol", "mmol", "g", "mg"] | None = None


class YieldResponse(BaseModel):
    mode: str
    balanced_equation: str
    product_formula: str
    limiting_reagents: list[str]
    reaction_extent_mol: float
    theoretical_amount_mol: float
    theoretical_mass_g: float
    molar_mass_g_mol: float
    actual_quantity: float | None
    actual_unit: str | None
    actual_amount_mol: float | None
    percentage_yield: float | None
    calculation_steps: list[str]
    notes: list[str]


class EquationBalanceRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    equation: str = Field(min_length=3, max_length=2048)


class BalancedSpecies(BaseModel):
    formula: str
    coefficient: int


class ElementBalance(BaseModel):
    reactants: int
    products: int


class EquationBalanceResponse(BaseModel):
    original_equation: str
    balanced_equation: str
    reactants: list[BalancedSpecies]
    products: list[BalancedSpecies]
    atom_counts: dict[str, ElementBalance]
    calculation_steps: list[str]
    notes: list[str]
