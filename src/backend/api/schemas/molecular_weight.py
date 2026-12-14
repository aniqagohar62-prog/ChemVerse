"""API schemas for molecular-weight calculations."""
from pydantic import BaseModel, ConfigDict, Field


class MolecularWeightRequest(BaseModel):
    """Input schema for formula-based molar-mass calculations."""

    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    formula: str = Field(
        min_length=1,
        max_length=256,
        description="Chemical formula, e.g. H2O, Ca(OH)2, or CuSO4·5H2O.",
        examples=["H2O"],
    )


class MolecularWeightResponse(BaseModel):
    """Structured and auditable molecular-weight calculation result."""

    formula: str
    element_counts: dict[str, int]
    atomic_weight_contributions: dict[str, float]
    molar_mass_g_mol: float
    unit: str
    calculation_steps: list[str]
    atomic_weight_source: str
    notes: list[str]
