# ChemVerse Acid-Base Calculators ? pH and pOH

## Purpose
Provide two independent concentration-based calculators in the Acid-Base Chemistry category:
- pH from hydrogen-ion concentration.
- pOH from hydroxide-ion concentration.

## Inputs and units
Each calculator accepts one positive, finite ion concentration in M, mM, uM, or nM. The pH tool interprets it as hydrogen-ion concentration [H+]; the pOH tool interprets it as hydroxide-ion concentration [OH-].

## Equations
- pH = -log10([H+])
- pOH = -log10([OH-])

The concentration is normalized to mol/L before taking the base-10 logarithm. The input concentration is a formal concentration approximation; the thermodynamic definitions use ion activity.

## Validation
- Concentration must be numeric, positive, finite, and non-boolean.
- Unit must be M, mM, uM, or nM.
- Converted concentration must remain positive and finite (underflow is rejected).
- The calculated result must be finite.
- API schemas reject extra fields.

## Scientific assumptions and limitations
- pH and pOH are rigorously defined using activity, not simply concentration. These calculators use concentration as an approximation and do not calculate activity coefficients.
- No temperature, ionic-strength, activity-coefficient, solvent, or electrode calibration correction is applied.
- pH and pOH are not artificially restricted to 0-14; negative values or values above 14 may be returned for suitable formal concentrations and nonstandard conditions.
- The relation pH + pOH = pKw depends on temperature and solution conditions. The calculators deliberately do not assume pKw = 14 or derive one result from the other.
- No significant-figure rounding policy is applied.

## Validation examples
| Input | Expected |
|---|---:|
| [H+] = 1e-3 M | pH = 3 |
| [H+] = 1e-7 M | pH = 7 |
| [OH-] = 1e-3 M | pOH = 3 |
| [OH-] = 1e-7 M | pOH = 7 |
| 1 mM (either ion) | corresponding pH/pOH = 3 |

These are deterministic software regression examples for the concentration-based equations.

## API
- POST /api/v1/calculators/ph
- POST /api/v1/calculators/poh

## Implementation status
Independent Python calculation functions, strict Pydantic schemas, FastAPI endpoints, unit/API tests, and Acid-Base Chemistry frontend panels.



## Strong acid/base calculator
- API: POST /api/v1/calculators/strong-acid-base.
- Accepts one strong acid or one strong base, analytical concentration in M/mM/uM/nM, and a manually supplied positive number of H+ or OH- equivalents per formula unit.
- Assumes complete dissociation and calculates the corresponding ion concentration, then pH for an acid or pOH for a base using -log10(ion concentration).
- The equivalence factor is explicitly user-supplied and must match the solute stoichiometry; it is not inferred from a formula.
- Limitations: ideal complete dissociation; one acid/base solute; water autoionization is neglected; concentration approximates activity; no activity-coefficient, temperature, ionic-strength, or non-ideal correction. pH is not inferred from pOH using a fixed 14 relationship.

## Weak acid/base equilibrium calculator
- API: POST /api/v1/calculators/weak-acid-base.
- Accepts one monoprotic weak acid (Ka) or one monoprotic weak base (Kb), analytical concentration in M/mM/uM/nM, and a positive equilibrium constant.
- Solves K = x^2/(C-x) using the exact quadratic root, returns equilibrium ion concentration, undissociated concentration, dissociation fraction, and pH (acid) or pOH (base).
- Limitations shown in the interface and API response: only monoprotic weak acids/bases; polyprotic systems not supported; buffer solutions and buffer-capacity calculations not supported; mixtures containing multiple acids or bases not supported; coupled equilibria/interactions among multiple acid-base species not modeled. Water autoionization is neglected; ideal concentration behavior is assumed; activity coefficients, temperature-dependent Ka/Kb, ionic strength, and non-ideal behavior are not modeled.
- Tests include known weak-acid/base values, high-dissociation limiting behavior, unit conversions, invalid inputs, endpoint validation, and visible scope limitations.



## Buffer preparation calculator
- API: POST /api/v1/calculators/buffer-preparation.
- Supports one acidic or basic conjugate pair. Inputs: target pH, pKa, total analytical buffer concentration, final volume, and optionally both component molar masses.
- Uses Henderson-Hasselbalch: pH = pKa + log10([base form]/[acid form]). For an acidic buffer, pKa is for HA and the ratio is [A-]/[HA]. For a basic buffer, pKa is for the conjugate acid BH+ and the ratio is [B]/[BH+]; users must not enter pKb in this field.
- The sum of the two conjugate-pair concentrations is the specified total buffer concentration. The engine returns each component concentration and mole amount. If both molar masses are supplied, theoretical component masses are also returned.
- Preparation guidance instructs dissolution below final volume, making up to final volume, mixing, and experimentally checking pH with a calibrated meter.
- Limitations: ideal concentration ratios are used rather than activities; no temperature, ionic-strength, activity-coefficient, stock-solution dilution, density, chemical compatibility, or reagent purity/hydrate correction is modeled. Choose the correct molar mass for the exact chemical form. Useful buffering is generally strongest near pH = pKa and often effective within approximately pKa ± 1. One conjugate pair only; polyprotic systems, multi-component buffers, competing equilibria, and buffer-capacity calculations are not modeled. Final pH must be verified experimentally.
- Test coverage: acidic/basic buffer cases, pH=pKa equal-component case, ratio and amount calculations, optional mass calculation, units, invalid inputs, API schema validation, and preparation/limitation text.
