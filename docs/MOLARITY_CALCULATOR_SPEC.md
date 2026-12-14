# ChemVerse Calculator 3 — Molarity Calculator

## Purpose
Calculate the molar concentration of a solution from either an amount of solute or a solute mass and chemical formula, together with the final solution volume. The calculation is implemented in a standalone Python domain engine and exposed through FastAPI and the combined Next.js calculator workspace.

## Supported input pathways

| Pathway | Solute input | Required units | Additional input |
|---|---|---|---|
| Amount-based | Amount of substance | umol, mmol, mol | Final solution volume in mL or L |
| Mass-based | Solute mass | mg, g, kg | Chemical formula and final solution volume in mL or L |

The mass-based pathway first calculates the amount of substance using the existing molecular-weight engine. It does not duplicate atomic-weight logic.

## Equations

For amount-based input:

\[c = \frac{n}{V}\]

For mass-based input:

\[n = \frac{m}{M}\qquad c = \frac{n}{V}\]

where c is amount concentration in mol/L, n is amount of substance in mol, V is the final solution volume in L, m is solute mass in g, and M is molar mass in g/mol. The output is provided in both mol/L (M) and mmol/L (mM).

## Unit conversions
- Amount: 1 umol = 10^-6 mol; 1 mmol = 10^-3 mol.
- Mass: 1 mg = 10^-3 g; 1 kg = 10^3 g.
- Volume: 1 mL = 10^-3 L.

## Scientific assumptions and limitations
- The entered volume must be the final volume of the solution after the solute has been dissolved and the solution made up to volume. It is not the starting solvent volume.
- The tool assumes the entered amount or mass corresponds to the solute in the final solution.
- It calculates formal amount concentration from the supplied values; it does not model activity, non-ideal solution behavior, density, temperature-dependent volume changes, solubility, dissociation, or chemical reaction during preparation.
- No automatic significant-figure rule is applied. Internal values are retained as floating-point numbers; display formatting is a presentation choice.
- Mass-based calculations inherit the formula parser and representative atomic-weight limitations of MOLECULAR_WEIGHT_SPEC.md. The installed RDKit periodic-table values are not yet a pinned CIAAW production dataset.
- Amount-based calculations do not require a chemical identity; the user is responsible for entering the amount of the intended solute.

## Validation examples

| Input | Expected concentration | Tolerance |
|---|---:|---:|
| 0.1 mol solute in 0.5 L final solution | 0.2 mol/L | floating-point comparison |
| 100 mmol solute in 250 mL final solution | 0.4 mol/L | floating-point comparison |
| 500 umol solute in 100 mL final solution | 0.005 mol/L | floating-point comparison |
| 5.844 g NaCl in 0.5 L final solution | approximately 0.2 mol/L | 2 × 10^-4 relative, using current RDKit representative weights |

These are software regression examples. The NaCl mass-based example inherits the atomic-weight source limitations documented in MOLECULAR_WEIGHT_SPEC.md.

## Implementation and validation status
- Implemented: independent molarity engine, explicit amount/mass basis, mass/amount/volume unit conversions, formula-based mass pathway, finite/positive result checks, calculation steps, provenance, and limitations.
- Implemented: `POST /api/v1/calculators/molarity` with Pydantic request/response schemas.
- Implemented: third selectable panel in the shared calculator workspace.
- Automated validation: domain and API tests included in the project suite; 94 Python tests passed after initial implementation.
- Frontend validation: ESLint, TypeScript, and optimized Next.js production build passed.
- Still required: post-change live HTTP/browser rendering check, responsive and keyboard-accessibility review, and independent scientific/UX acceptance review.
