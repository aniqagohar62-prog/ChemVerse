# ChemVerse Calculator 4 — Dilution Calculator

## Purpose
Solve one unknown in a simple dilution using the conservation relationship C1 × V1 = C2 × V2. The user selects the unknown and supplies the other three quantities.

## Definitions
- C1: initial (stock) solution concentration.
- V1: initial aliquot volume taken from the stock solution.
- C2: final concentration after dilution.
- V2: final total solution volume after dilution.

## Supported units
- Concentration: M, mM, uM, nM. C1 and C2 share one selected unit.
- Volume: L, mL, uL. V1 and V2 share one selected unit.
- Internal calculations convert concentration to mol/L and volume to L. The solved value is converted back to the selected display unit.

## Equations
- Solve C1: C1 = (C2 × V2) / V1.
- Solve V1: V1 = (C2 × V2) / C1.
- Solve C2: C2 = (C1 × V1) / V2.
- Solve V2: V2 = (C1 × V1) / C2.
- Dilution factor: C1 / C2.
- Estimated solvent volume to add: V2 − V1.

## Validation and scientific assumptions
- Exactly one variable must be selected as unknown; the other three must be positive finite numeric values.
- Concentration and volume units must be supported and are consistent within each quantity pair.
- A dilution requires C1 ≥ C2 and V2 ≥ V1. Equal concentrations/volumes are allowed and represent no net dilution.
- The same solute is assumed to be conserved: no reaction, precipitation, adsorption, degradation, or solute loss occurs.
- V2 is the final total solution volume, not the solvent volume added. V2 − V1 is only an ideal estimate of the solvent volume to add.
- The relationship does not account for non-additive volume effects, temperature, activity coefficients, or non-ideal solution behavior.
- This calculator handles simple dilution only; it does not calculate mixing of different stock solutions or serial-dilution uncertainty propagation.

## Regression examples
- 1.0 M stock, 10 mL aliquot, final volume 100 mL → 0.1 M final concentration.
- 2.0 M stock, 5 mL aliquot, 0.5 M final concentration → 20 mL final solution volume.
- 1.0 M stock, 0.2 M final concentration, 50 mL final volume → 10 mL stock aliquot.
- 10 mL aliquot of 0.1 M solution diluted to 100 mL → 0.01 M final concentration.

These are algebraic regression examples; independent scientific review and documented reference sign-off remain part of the Release 1 acceptance gate.

## Implementation and validation status
- Implemented as an independent Python domain engine and versioned FastAPI endpoint.
- Integrated as Calculator 04 in the existing combined Next.js workspace.
- Automated tests cover all four solved variables, unit conversions, equal-concentration case, invalid/missing values, invalid units, dilution constraints, numeric overflow, and unit-conversion underflow.
- Scientific review, full browser interaction, keyboard accessibility, and responsive-layout checks remain required.
