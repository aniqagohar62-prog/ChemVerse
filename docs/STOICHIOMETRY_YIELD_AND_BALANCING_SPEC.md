# Stoichiometry: Yield and Equation Balancing Calculators

## Theoretical Yield
- Inputs: balanced neutral chemical equation; one amount for every reactant (mol, mmol, g, or mg); selected product formula.
- Method: reuse limiting-reagent calculation, select the requested product, and report theoretical product amount (mol) and mass (g).
- Theoretical yield is the stoichiometric maximum under the supplied reaction assumptions, not an experimental measurement.

## Percentage Yield
- Inputs: same balanced equation, all reactant quantities, selected product, and actual isolated product quantity (mol, mmol, g, or mg).
- Method: convert actual product amount to mol and calculate percentage yield = actual yield / theoretical yield × 100.
- Values above 100% are retained and flagged in explanatory notes rather than clipped; they can indicate residual solvent, impurities, side products, or measurement/stoichiometry errors.
- Actual and theoretical product must refer to the same chemical form and purity basis.

## Chemical Equation Balancing
- Inputs: equation with reactant and product species already identified, separated by ->, →, or =.
- Method: parse supported neutral formulas, construct an element-conservation matrix, solve its nullspace with exact rational arithmetic, convert to smallest positive integer coefficients, and verify atom counts.
- A unique one-dimensional positive solution is required. Under-specified or ambiguous reaction networks are rejected.
- The tool does not predict products, infer reaction conditions, or balance ionic/redox half-reactions.

## Shared assumptions and limitations
- Formula support and molar masses reuse the existing ChemVerse formula parser and RDKit representative atomic-weight source.
- Ionic charges, electron bookkeeping, phase labels, and reaction networks are not supported.
- Equations must contain the correct species; balancing only determines coefficients.
- Side reactions, incomplete conversion, product loss, purity/assay corrections, and experimental uncertainties are not modeled.
