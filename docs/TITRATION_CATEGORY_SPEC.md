# Category 04 — Titration

## Tools and scientific scope

1. **Acid-Base Titration Calculator** — calculates theoretical equivalence volume and, optionally, whether an entered titrant addition is below, at, or beyond equivalence. Uses equivalent balance: analyte equivalents = titrant equivalents.
2. **Molarity Determination** — calculates molarity from a supplied amount of solute and final solution volume. This is a standalone concentration determination; it does not infer an unknown from titration data.
3. **Normality Determination** — calculates normality from molarity and a user-supplied reaction-specific n-factor. The factor is not inferred.
4. **Equivalent Weight** — calculates equivalent weight as molar mass divided by n-factor. Molar mass may be entered or obtained from a supported formula.
5. **Titration Endpoint Analysis** — compares an observed endpoint volume with a calculated theoretical equivalence volume; reports endpoint bias and relative error. It does not predict indicator color or experimental pH.
6. **Titration Curve Generation** — generates theoretical pH vs titrant-volume points for strong-acid/strong-base and monoprotic weak-acid/strong-base systems. Uses ideal aqueous behavior at 25 °C and Kw = 1e-14. The weak-acid curve solves the monoprotic acid charge balance numerically.
7. **Unknown Concentration Determination** — calculates unknown analyte molarity from standardized titrant concentration, equivalence volume, analyte aliquot volume, and reaction-specific equivalence factors.

## Units
- Concentration: M, mM, uM.
- Volume: L, mL, uL.
- Amount: mol, mmol, umol.
- Equivalent weight: g/eq; normality: eq/L and meq/L.

## Assumptions and limitations
- Equivalence factors are user-supplied and must match the balanced reaction and chosen equivalence definition.
- Calculations assume one quantitative reaction, known/standardized titrant, and no interfering reactions.
- Equivalence point and observed indicator endpoint are distinct; endpoint analysis only compares their volumes.
- Molarity from amount/volume and normality from M × n-factor are general concentration calculations, presented in the Titration category for titration workflows.
- Titration curves are theoretical, not experimental data. Only strong-acid/strong-base and monoprotic weak-acid/strong-base curves are currently supported.
- Curve model assumes ideal aqueous solutions at 25 °C, Kw = 1.0 × 10^-14; activities, ionic strength, electrode behavior, indicator transitions, and non-ideal effects are not modeled.
- Formula-derived molar masses inherit the shared RDKit representative atomic-weight limitations.

## Reference cases
- 25.0 mL of 0.100 M monoprotic acid titrated by 0.100 M monoprotic base: equivalence volume = 25.0 mL.
- 2.00 mmol in 100.0 mL: molarity = 0.0200 M.
- 0.100 M with n-factor 2: normality = 0.200 eq/L.
- H2SO4 formula mass approximately 98.078 g/mol and n-factor 2: equivalent weight approximately 49.039 g/eq.
- 25.1 mL observed vs 25.0 mL theoretical equivalence: +0.1 mL bias; +0.4% relative endpoint error.
- 20.0 mL of 0.100 M titrant for a 25.0 mL aliquot with 1:1 stoichiometry: unknown analyte concentration = 0.0800 M.
