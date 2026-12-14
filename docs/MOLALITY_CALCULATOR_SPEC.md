# ChemVerse Calculator 05 — Molality Calculator

## Purpose
Calculate the molality of a solute from either its amount of substance or its mass and chemical formula, together with the mass of the solvent. IUPAC defines molality as amount of entities of a solute divided by the mass of the solvent. The SI unit is mol/kg. See the IUPAC Gold Book and NIST Guide to the SI references below.

## Supported input pathways

| Pathway | Solute input | Required units | Additional input |
|---|---|---|---|
| Amount-based | Amount of substance | umol, mmol, mol | Solvent mass in mg, g, or kg |
| Mass-based | Solute mass | mg, g, kg | Chemical formula and solvent mass in mg, g, or kg |

The mass-based pathway calculates the solute amount using the existing molecular-weight engine. It does not duplicate atomic-weight logic.

## Equation

\[
b_B = \frac{n_B}{m_A}
\]

where:
- \(b_B\) is the molality of solute B in mol/kg;
- \(n_B\) is the amount of solute B in mol;
- \(m_A\) is the mass of solvent A in kg.

For mass-based solute input:

\[
n_B = \frac{m_B}{M_B}
\qquad
b_B = \frac{m_B/M_B}{m_A}
\]

The API returns mol/kg and mmol/kg. The interface labels the quantity and unit explicitly rather than using the obsolete unit symbol m for mol/kg.

## Unit conversions
- Amount: 1 umol = 10^-6 mol; 1 mmol = 10^-3 mol.
- Solute mass: 1 mg = 10^-3 g; 1 kg = 10^3 g.
- Solvent mass: 1 mg = 10^-6 kg; 1 g = 10^-3 kg.

## Scientific assumptions and limitations
- The denominator is the mass of solvent alone, not the total mass of the solution.
- The entered solute amount is assumed to be the amount present in the solution; the tool does not model solubility limits, reaction, dissociation, precipitation, or loss.
- The calculator handles one solute amount per calculation. It does not model mixed-solvent conventions or multicomponent speciation.
- No significant-figure rounding rule is applied. Internal values are retained as floating-point numbers; display formatting is a presentation choice.
- Mass-based calculations inherit the formula parser and representative atomic-weight limitations of MOLECULAR_WEIGHT_SPEC.md. The installed RDKit periodic-table values are not yet a pinned CIAAW production dataset.
- Molality is based on solvent mass, not solution volume; no volume or density input is required.

## Validation examples

| Input | Expected molality | Tolerance |
|---|---:|---:|
| 0.1 mol solute in 0.5 kg solvent | 0.2 mol/kg | floating-point comparison |
| 100 mmol solute in 250 g solvent | 0.4 mol/kg | floating-point comparison |
| 500 umol solute in 100 g solvent | 0.005 mol/kg | floating-point comparison |
| 5.844 g NaCl in 0.5 kg solvent | approximately 0.2 mol/kg | 2 × 10^-4 relative, using current RDKit representative weights |

These are software regression examples. The NaCl mass-based example inherits the atomic-weight source limitations documented in MOLECULAR_WEIGHT_SPEC.md.

## Implementation and validation status
- Implemented: independent molality engine, explicit amount/mass basis, solute and solvent mass unit conversions, formula-based mass pathway, finite/positive result checks, calculation steps, provenance, and limitations.
- Implemented: `POST /api/v1/calculators/molality` with Pydantic request/response schemas.
- Implemented: fifth selectable panel in the shared calculator workspace.
- Automated validation: domain and API tests included in the project suite; 150 Python tests passed after initial implementation.
- Frontend validation: ESLint, TypeScript, and optimized Next.js production build passed.
- Still required: live HTTP/browser interaction check, responsive and keyboard-accessibility review, and independent scientific/UX acceptance review.

## References
1. IUPAC, *Compendium of Chemical Terminology (Gold Book)*, 5th ed. (2025), “molality,” M03970. https://doi.org/10.1351/goldbook.M03970
2. NIST, *Guide to the SI*, Chapter 8, Section 8.6.8, “Molality of solute B.” Defines molality as amount of substance divided by solvent mass, with SI unit mol/kg. https://www.nist.gov/pml/special-publication-811/nist-guide-si-chapter-8
