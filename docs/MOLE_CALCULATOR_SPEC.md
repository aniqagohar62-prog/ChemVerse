# ChemVerse Calculator 2 — Mole Calculator

## Purpose
Convert between sample mass, amount of substance, and number of specified elementary entities. The calculator uses a separate domain engine, a versioned FastAPI endpoint, and a dedicated Next.js page.

## Supported operations and equations

| Operation | Inputs | Output | Equation |
|---|---|---|---|
| Mass to moles | Positive mass in mg, g, or kg; chemical formula | mol | n = m / M |
| Moles to mass | Positive amount in umol, mmol, or mol; chemical formula | g | m = n × M |
| Particles to moles | Positive whole-number entity count | mol | n = N / Nₐ |
| Moles to particles | Positive amount in umol, mmol, or mol | particles | N = n × Nₐ |

Here, m is mass in grams, M is molar mass in g/mol, n is amount in moles, N is the number of specified entities, and Nₐ is the Avogadro constant.

## Unit conversions
- Mass inputs are normalized to grams: 1 mg = 0.001 g; 1 kg = 1000 g.
- Amount inputs are normalized to moles: 1 umol = 10⁻⁶ mol; 1 mmol = 10⁻³ mol.
- Mass-conversion results are returned in mol or g; particle-conversion results are returned in mol or particles.

## Scientific constants and dependencies
The Avogadro constant is fixed exactly at 6.022 140 76 × 10²³ mol⁻¹ in the SI. The mole is the amount of substance containing exactly this number of specified elementary entities. The entity must be understood as the appropriate atom, molecule, ion, electron, or specified group of particles for the substance and calculation.

Authoritative source: BIPM, SI defining constants and SI base unit "mole":
- https://www.bipm.org/en/measurement-units/si-defining-constants
- https://www.bipm.org/en/si-base-units/mole

Mass-to-mole and mole-to-mass operations call the existing molecular-weight engine. Its atomic weights currently come from the installed RDKit periodic table and are not yet a pinned CIAAW production dataset. Therefore, mass-conversion results inherit the molecular-weight calculator's representative-atomic-weight limitation and must not be presented as higher precision than that source supports.

## Input validation and limitations
- Quantity must be positive and finite.
- Particle-count input must be a whole number; fractional entity counts are rejected.
- Formula is required for mass conversions and must follow the syntax documented in MOLECULAR_WEIGHT_SPEC.md.
- Particle conversions do not require a chemical formula. The user is responsible for interpreting "particles" as the correct specified elementary entity.
- No automatic significant-figure rule is applied. The calculation engine retains its numerical result; the interface formats it for readability.
- The computed particle count from an amount in moles is an unrounded mathematical result. A displayed fractional value is an estimate from the supplied amount, not a claim that a physical sample contains a fractional entity.
- This calculator does not handle reaction stoichiometry, limiting reagents, solution concentration, or gas-law conversions.

## Validation examples
| Input | Expected result | Tolerance |
|---|---:|---:|
| 18.015 g H2O → moles | approximately 1 mol | 1 × 10⁻⁶ relative |
| 1 mol H2O → mass | approximately 18.015 g | 0.002 g |
| 6.02214076 × 10²³ particles → moles | exactly 1 mol | floating-point comparison |
| 1 mol → particles | 6.02214076 × 10²³ particles | floating-point comparison |
| 1000 mg H2O → moles | 1 / 18.015 mol | 1 × 10⁻⁶ relative |

The test suite checks supported operations, unit conversions, missing formulas, incompatible units, malformed formulas, non-finite and non-positive inputs, and fractional particle counts. These tests establish software behavior; mass-conversion scientific precision remains bounded by the molecular-weight dataset review.
