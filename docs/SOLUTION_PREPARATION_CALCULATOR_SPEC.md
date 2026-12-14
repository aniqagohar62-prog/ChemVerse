# Solution Preparation Calculator Specification

## Purpose
Calculate the amount of solute needed to prepare a solution at a target molar concentration and final volume. Two workflows are supported: preparation from a solid reagent and preparation by dilution of a stock solution.

## Workflow A — From a solid solute
Inputs:
- Solute chemical formula.
- Target concentration: M, mM, or µM.
- Final solution volume: mL or L.

Equations:
- Required amount: n = c × V, with c in mol/L and V in L.
- Required mass: m = n × Mᵣ, with molar mass Mᵣ in g/mol and mass m in g.

Outputs:
- Required amount in mol.
- Molar mass in g/mol.
- Required solute mass in g.
- Ordered preparation instructions and calculation steps.

## Workflow B — From a stock solution
Inputs:
- Stock concentration: M, mM, or µM.
- Target concentration: M, mM, or µM.
- Final solution volume: mL or L.

Equation:
- C₁V₁ = C₂V₂
- Required stock aliquot: V₁ = C₂V₂/C₁.

Outputs:
- Required stock aliquot in L and mL.
- Ideal volume difference (V₂ − V₁) in L.
- Ordered preparation instructions and calculation steps.

## Validation
- All numerical inputs must be positive, finite, and non-boolean.
- Concentration and volume units must be from the supported sets.
- Stock concentration must be greater than or equal to target concentration.
- A formula is required for solid-solute preparation and prohibited for stock dilution.
- Stock concentration fields are required for dilution and prohibited for solid-solute preparation.
- API rejects unexpected fields.

## Scientific assumptions and limitations
- The requested volume is the final total solution volume. For solid preparation, dissolve the solute in a portion of solvent and then make up to the final mark.
- For stock dilution, the calculated volume difference is an ideal estimate only. Transfer the calculated stock aliquot and make up to the final volume; do not assume volumes are perfectly additive.
- Assumes the same solute species is conserved during dilution without reaction, precipitation, adsorption, or loss.
- No purity, assay, hydration-state, solvate, or reagent degradation correction is applied.
- Solid preparation uses the ChemVerse molecular-weight engine and inherits its supported-formula and representative atomic-weight limitations.
- No significant-figure rounding policy is applied.

## Validation examples
1. Prepare 1.000 L of 0.100 M NaCl: n = 0.100 mol; using Mᵣ ≈ 58.443 g/mol, required mass ≈ 5.844 g.
2. Prepare 250 mL of 100 mM NaCl: n = 0.0250 mol; required mass ≈ 1.461 g.
3. Prepare 100 mL of 0.100 M solution from 1.00 M stock: measure 10.0 mL stock and make up to 100 mL final volume.
4. Prepare 250 mL of 50 mM solution from 500 mM stock: measure 25.0 mL stock and make up to 250 mL final volume.

## API
POST /api/v1/calculators/solution-preparation
