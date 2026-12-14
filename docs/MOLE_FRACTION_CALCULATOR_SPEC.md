# Mole Fraction Calculator Specification

## Purpose
Calculate the mole fraction of each component in a binary or multicomponent mixture.

## Definition
For component i:
x_i = n_i / sum(n_j)
where n_i is the amount of substance of component i and the denominator is the total amount of substance of all components supplied.

Mole fraction is dimensionless. For a complete mixture, the sum of component mole fractions equals 1 (within numerical precision).

## Inputs and supported units
- 2–20 components in the API; 2–10 components in the current frontend.
- Each component has a unique, non-empty name, positive finite amount, and amount unit.
- Supported amount units: mol, mmol, umol. All amounts are converted to mol before summation.

## Validation
- Reject fewer than two or more than twenty components.
- Reject blank/duplicate names, names over 80 characters, booleans, nonnumeric, nonpositive, nonfinite amounts, and unsupported units.
- Every component in the mixture must be entered. The calculator normalizes only over supplied components.
- Amounts must refer to the same mixture sample.

## Assumptions and limitations
- This is an amount-based calculation; it does not infer moles from mass, chemical formula, density, volume, or reaction stoichiometry.
- No significant-figure rounding policy is applied.
- Does not model non-ideal mixture behavior or activity.

## Validation examples
1. 1 mol A + 1 mol B -> x_A = 0.5, x_B = 0.5.
2. 3 mol A + 1 mol B -> x_A = 0.75, x_B = 0.25.
3. 1 mol A + 500 mmol B + 250000 umol C -> x_A = 4/7, x_B = 2/7, x_C = 1/7.

## API
POST /api/v1/calculators/mole-fraction
