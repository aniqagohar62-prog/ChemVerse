# ChemVerse Acid-Base Calculators ? Hydrogen- and Hydroxide-Ion Concentration

## Purpose
Provide two independent inverse calculators in the Acid-Base Chemistry category:
- Hydrogen-ion concentration from pH.
- Hydroxide-ion concentration from pOH.

## Equations
- [H+] = 10^(-pH)
- [OH-] = 10^(-pOH)

The equations invert the concentration-based logarithmic forms used by the companion pH and pOH calculators. For thermodynamic pH/pOH, the exponential gives ion activity; concentration is estimated by assuming the relevant activity coefficient is approximately 1.

## Inputs and outputs
Each tool accepts one finite numeric pH or pOH value. Results include mol/L, mmol/L, umol/L, and nmol/L, calculation steps, and scientific limitations.

## Validation
- Input must be numeric, non-boolean, and finite.
- No arbitrary 0?14 input restriction is imposed.
- The calculated molar concentration must be positive and finite in the supported floating-point range.
- All displayed unit conversions must remain finite.
- API schemas reject extra fields.

## Scientific assumptions and limitations
- pH and pOH are rigorously defined using activity. The reported concentration assumes activity coefficient approximately 1.
- Actual concentration can differ in non-ideal solutions; ionic strength, solvent, temperature, and activity coefficients are not modeled.
- The tools do not infer pH from pOH or vice versa, and do not assume pH + pOH = 14. The water ion-product constant is temperature- and condition-dependent.
- No significant-figure rounding policy is applied.

## Validation examples
| Input | Expected concentration |
|---|---:|
| pH = 0 | [H+] = 1 mol/L |
| pH = 3 | [H+] = 1e-3 mol/L |
| pH = 7 | [H+] = 1e-7 mol/L |
| pOH = 3 | [OH-] = 1e-3 mol/L |
| pOH = 7 | [OH-] = 1e-7 mol/L |
| pOH = 14 | [OH-] = 1e-14 mol/L |

These are deterministic regression examples for the idealized concentration estimate.

## API
- POST /api/v1/calculators/hydrogen-ion-concentration
- POST /api/v1/calculators/hydroxide-ion-concentration

## Implementation
Independent domain functions, strict Pydantic schema, FastAPI endpoints, unit/API tests, and separate Acid-Base Chemistry frontend panels.
