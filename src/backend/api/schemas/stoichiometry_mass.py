"""Pydantic schemas for mass-to-mass stoichiometry."""
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class MassToMassRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    equation: str = Field(min_length=3, max_length=2048)
    basis_reactant: str = Field(min_length=1, max_length=256)
    input_mass: float = Field(gt=0, allow_inf_nan=False)
    input_mass_unit: Literal["mg", "g", "kg"]


class MassStoichiometrySpeciesOutput(BaseModel):
    formula: str
    coefficient: int
    amount_mol: float
    molar_mass_g_mol: float
    mass_g: float


class MassToMassResponse(BaseModel):
    balanced_equation: str
    basis_reactant: str
    input_mass: float
    input_mass_unit: str
    input_mass_g: float
    input_amount_mol: float
    reaction_extent_mol: float
    reactants: list[MassStoichiometrySpeciesOutput]
    products: list[MassStoichiometrySpeciesOutput]
    calculation_steps: list[str]
    notes: list[str]
