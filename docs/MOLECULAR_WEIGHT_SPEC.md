# ChemVerse Calculator 1 — Molecular Weight / Molar Mass

## Purpose
Calculate the molar mass of a compound from a chemical formula and show the element-by-element contribution. The scientific calculation is implemented independently of the web interface and API.

## Input syntax
- Element symbols and integer subscripts, for example H2O, C6H12O6, and NaCl.
- Parenthetical groups and integer multipliers, for example Ca(OH)2 and (NH4)2SO4.
- Hydrate components separated by a middle dot (·) or ASCII period (.), for example CuSO4·5H2O.
- An optional leading integer coefficient is accepted for a hydrate component.

Whitespace is ignored. Formula length and atom counts are bounded to prevent pathological input.

## Calculation
For each element:

element contribution = atom count × representative atomic weight

The molar mass is the sum of all element contributions and is reported in g/mol. The engine retains full floating-point precision; display rounding belongs to the presentation layer.

## Atomic-weight source and scientific limitations
Numerical atomic weights are obtained from the RDKit periodic table included in the verified development environment; the RDKit API documents the GetAtomicWeight method. The CIAAW 2024 standard-atomic-weight table is the authoritative reference for standard atomic weights. RDKit's representative values are not a pinned copy of the CIAAW 2024 table, so the production dataset must be reviewed and version-pinned before public release. Sources: https://www.rdkit.org/docs/source/rdkit.Chem.rdchem.html and https://www.ciaaw.org/atomic-weights.htm. For several elements, CIAAW reports intervals because normal terrestrial isotopic composition varies. A representative value therefore cannot describe every physical sample exactly. The result is an ordinary formula-based estimate, not an isotope-specific mass measurement.

The calculator rejects elements for which CIAAW does not provide a standard atomic weight in its current table. It does not currently parse ionic charges, isotope labels (such as [13C]), fractional occupancies, coordination/polymer notation, or arbitrary bracketed groups.

The CIAAW also notes that dalton (Da) and g/mol are not strictly identical under the post-2019 SI definitions, although the difference is negligible for routine chemistry. This tool reports molar mass in g/mol rather than claiming an exact molecular mass in Da.

## Validation examples
Expected values below are regression checks against the representative atomic weights in the verified RDKit development environment, with a 0.002 g/mol tolerance unless noted.

| Formula | Expected molar mass (g/mol) |
|---|---:|
| H2O | 18.015 |
| C2H6O | 46.069 |
| C6H12O6 | 180.156 |
| Ca(OH)2 | 74.092 |
| (NH4)2SO4 | 132.141 |
| NaCl | 58.443 |
| CuSO4·5H2O | approximately 249.684 (0.01 g/mol tolerance) |

These are software regression examples, not a substitute for comparing the deployed atomic-weight dataset against a pinned authoritative release. Before public release, pin and record the atomic-weight dataset/version and independently review representative values.

## Current implementation boundary
- Implemented: formula parsing, nested parentheses, hydrate components, element counts, per-element contributions, molar-mass result, and validation errors.
- Implemented: FastAPI endpoint and Pydantic request/response schemas.
- Implemented: Next.js calculator form, example inputs, result summary, element contribution table, calculation steps, and scientific notes.
- Not yet implemented: CSV/PDF export, user-selectable display precision, production atomic-weight dataset pinning, and automated browser-level tests.
