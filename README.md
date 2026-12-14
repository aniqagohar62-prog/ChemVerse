# ChemVerse

**Tagline:** Transform Chemistry from Laboratory to Technology.

ChemVerse is a modular, browser-based chemistry and scientific technology platform for students, educators, laboratory users, and computational researchers.

## Approved technology direction
- **Frontend:** Next.js + React + TypeScript
- **Backend:** FastAPI + Python
- **Architecture:** Modular monolith with independently testable chemistry modules and a versioned API.
- **Development priority:** Complete Release 1 (ChemVerse Essentials) before later releases.

## Project principles
- Local project files are the source of truth.
- Develop and validate one module at a time.
- Preserve the existing NLO-GJF Generator during integration.
- Keep scientific calculations independent of the user interface.
- Validate formulas, units, precision, assumptions, and outputs against documented references or known examples.
- Clearly distinguish experimental, simulated, calculated, and predicted data.
- Never report a calculation as validated without checking it.

## Project layout
The current src-based directory structure is retained. See ARCHITECTURE.md for the approved direction and current layout. The detailed Release 1 scope is in docs/RELEASE_1_PLAN.md.

## Development status
Twenty-four Release 1 calculator tools are implemented, including molecular weight / molar mass, mole conversions, limiting reagent, excess reagent, theoretical yield, percentage yield, chemical equation balancing, solution chemistry, and acid-base chemistry tools. Each has an independent Python domain engine and FastAPI endpoint; the frontend groups nine solution-focused calculators under Solution Chemistry, seven tools under Acid-Base Chemistry, and molecular weight, mole conversions, limiting reagent, excess reagent, theoretical yield, percentage yield, equation balancing, and mass-to-mass stoichiometry under Stoichiometry. The normality calculator accepts a manually supplied, reaction-specific n-factor and does not infer it from a chemical formula. The molality tool calculates amount of solute per kilogram of solvent; the dilution tool solves C1, V1, C2, or V2 using C1V1 = C2V2. The current Python suite has 468 passing tests; frontend ESLint, TypeScript checking, and optimized production build passed after mass-to-mass stoichiometry integration. See TESTING.md for verification details. Scientific acceptance work remains, including pinning the atomic-weight dataset and browser-level UX checks. Development setup instructions are in docs/DEVELOPMENT_SETUP.md. The existing `research` Conda environment and Jupyter setup were reused; no Jupyter extensions were installed.

## Existing NLO-GJF Generator
The existing Streamlit project remains at C:\Desktop\NLO-GJF-GENERATOR. It is being treated as a separate reference implementation until its tests, dependencies, and scientific workflows can be validated. It has not been moved or modified.

## Local development
See docs/DEVELOPMENT_SETUP.md for environment details, dependency installation, backend/frontend startup commands, and verification commands.


## Calculator 06 — Normality
Normality calculator supports amount-based or mass-based solute inputs, a manually entered reaction n-factor, and final solution volume. It reports N (eq/L), meq/L, molarity, calculation steps, and limitations. The n-factor must be supplied for the specific reaction; it is not inferred from the chemical formula. See `docs/NORMALITY_CALCULATOR_SPEC.md`.


## Calculator 07 — Percentage concentration
Supports % w/w, % w/v, and % v/v with explicit unit conversion, calculation steps, and validation. It uses total solution mass or final total solution volume, not solvent quantity. See `docs/PERCENTAGE_CONCENTRATION_SPEC.md`.


## Calculator 08 — Mole fraction
Calculates the dimensionless mole fraction of each component in a binary or multicomponent mixture from mol, mmol, or umol inputs. All components in the mixture must be entered. See `docs/MOLE_FRACTION_CALCULATOR_SPEC.md`.

## Calculator 09 — PPM and PPB
Calculates ppm and ppb from mass fraction (mg/kg and ug/kg), or reports mass/volume concentration as mg/L and ug/L. It does not assume density when converting between these bases. See `docs/PPM_PPB_CALCULATOR_SPEC.md`.

## Calculator 10 — Mass concentration
A separate mass-per-volume calculator accepts solute mass in ng, µg, mg, g, or kg and final solution volume in µL, mL, or L. It reports equivalent values in g/L, mg/L, µg/L, kg/m³, mg/mL, µg/mL, and g/mL. It does not infer molarity, density, ppm, or ppb. See `docs/MASS_CONCENTRATION_CALCULATOR_SPEC.md`.

## Calculator 11 — Solution preparation
Calculates the required mass of a solid reagent for a target molarity and final volume, or the stock-solution aliquot needed to prepare a target molarity by dilution. Supports M, mM, and µM concentrations and mL/L final volumes. Includes preparation steps and limitations. See `docs/SOLUTION_PREPARATION_CALCULATOR_SPEC.md`.


## Chemistry calculator categories
The calculator workspace is organized into three categories:
1. **Solution Chemistry:** molarity, molality, normality, dilution, percentage concentration, mole fraction, PPM/PPB, mass concentration, and solution preparation.
2. **Acid-Base Chemistry:** pH, pOH, hydrogen-ion concentration, and hydroxide-ion concentration calculators.
3. **Stoichiometry:** molecular weight / molar mass, mole conversions, limiting reagent, excess reagent, theoretical yield, percentage yield, and chemical equation balancing.

These are frontend navigation groups. Existing domain engines, API routes, and scientific calculations remain independent and unchanged.


### Acid-Base calculators
The Acid-Base Chemistry category currently includes:
- pH Calculator: calculates pH from a positive hydrogen-ion concentration [H+].
- pOH Calculator: calculates pOH from a positive hydroxide-ion concentration [OH-].
Both accept M, mM, uM, and nM, convert to mol/L, and show calculation steps and scientific limitations. Concentration is used as an approximation to activity; temperature-dependent pKw is not assumed.


### Inverse Acid-Base calculators
- Hydrogen Ion Concentration: estimates [H+] from pH using [H+] = 10^(-pH).
- Hydroxide Ion Concentration: estimates [OH-] from pOH using [OH-] = 10^(-pOH).
Both return mol/L, mmol/L, umol/L, and nmol/L. They assume an activity coefficient of approximately 1 when converting thermodynamic pH/pOH to concentration; see docs/ION_CONCENTRATION_CALCULATORS_SPEC.md.


## Stoichiometry: Reactant and Product Mass Calculator
- The Mass-to-Mass Stoichiometry tool uses one known reactant mass and a balanced equation to calculate the stoichiometrically required masses of all reactants and theoretical masses of all products.
- Supported known-mass units: mg, g, and kg. Output masses are reported in grams, with amounts in moles and calculation steps.
- This tool assumes all other reactants are available in the exact stoichiometric amounts required; it does not identify the limiting reagent or predict experimental yield.
- Scientific scope and reference examples: `docs/STOICHIOMETRY_MASS_TO_MASS_SPEC.md`.

## Category 04 — Titration (7 tools)
- Acid-Base Titration Calculator: calculates theoretical equivalence volume and optionally classifies an entered titrant addition as before, at, or beyond equivalence.
- Molarity Determination: amount of solute divided by final solution volume.
- Normality Determination: molarity multiplied by a user-supplied reaction-specific n-factor.
- Equivalent Weight: molar mass divided by n-factor; accepts a supported formula or supplied molar mass.
- Titration Endpoint Analysis: compares observed endpoint volume with theoretical equivalence volume and reports signed bias and relative error.
- Titration Curve Generation: theoretical pH-versus-volume curve for strong-acid/strong-base and monoprotic weak-acid/strong-base systems.
- Unknown Concentration Determination: calculates unknown analyte concentration from standardized titrant and equivalence-volume data.

The category is available in the unified frontend workspace and exposes seven POST endpoints under /api/v1/calculators/titration/. The interface supplies a tool-specific JSON example and displays the validated API result, calculation steps, and scientific notes. See docs/TITRATION_CATEGORY_SPEC.md for exact schemas, units, reference cases, and limitations. Curves assume ideal aqueous behavior at 25 °C; equivalence factors and n-factors must be chosen for the actual reaction.


## ChemVerse Homepage — Two Scientific Workspaces
The homepage now provides two primary destinations: **Chemistry Calculators** and **Spectroscopy Studio**. The Chemistry Calculators destination preserves the existing 31 calculators and the established category order: Solution Chemistry (9), Acid-Base Chemistry (7), Stoichiometry (8), and Titration (7). Spectroscopy Studio provides five technique workspaces: UV-Visible, FTIR, Raman, Fluorescence, and NMR. See docs/SPECTROSCOPY_STUDIO_SPEC.md for input formats, processing methods, scientific limitations, data preservation, and API details.
