# ChemVerse Testing Guide

## Current baseline
ChemVerse now has a Next.js frontend and FastAPI backend foundation. Twenty-three calculator tools (molecular weight, mole conversions, limiting reagent, excess reagent, theoretical yield, percentage yield, chemical equation balancing, molarity, molality, dilution, normality, percentage concentration, mole fraction, PPM/PPB, mass concentration, solution preparation, pH, pOH, hydrogen-ion concentration, hydroxide-ion concentration, strong/weak acid-base, and buffer preparation) are integrated across their domain engines and API endpoints. The frontend groups nine tools under Solution Chemistry, seven tools under Acid-Base Chemistry, and seven tools under Stoichiometry.

Available local toolchain: Node.js 24.22.2, npm.cmd/npx.cmd 11.19.1, Git 2.55.0, and an existing Conda environment at C:\Users\aniqa\miniconda3\envs\research with Python 3.11.15. PowerShell script shims npm.ps1/npx.ps1 are blocked by the current execution policy; the .cmd launchers work, so do not change the machine-wide script policy for this project.

The existing NLO-GJF Generator has three test files containing 18 test functions by source inspection. They were run successfully in a separate temporary copy using the existing Conda environment.

Verified NLO environment: Python 3.11.15, pytest 9.2.0, RDKit 2026.03.2, Streamlit 1.68.0, pandas 3.0.3, py3Dmol 3.0.0, and stmol installed.

Baseline result: python -m pytest -q â€” 18 passed in 1.17s. Python syntax compilation of app.py and the three modules also passed. The original NLO-GJF project was not modified. This is a software test baseline, not scientific verification of Gaussian route templates.

## ChemVerse calculator baseline
- Environment: existing Conda `research` environment, Python 3.11.15, pytest 9.2.0, RDKit 2026.03.2.
- Command: `python -m pytest -q` from `C:\Desktop\ChemVerse`.
- Previous baseline: 69 passed before Calculator 3.
- Previous result after Calculator 3: 94 passed.
- Current result after Calculator 4: 124 passed (`python -m pytest -q`).
- Result after Calculator 5: 150 passed.
- Result after Calculator 6: 171 passed.
- Result after Calculator 7: 195 passed.
- Result after Calculator 8: 219 passed.
- Result after Calculator 9: 242 passed (python -m pytest -q).
- Result after Calculator 10: 270 passed (python -m pytest -q), including the mass-concentration domain and API tests.
- Result after Calculator 11: 297 passed (python -m pytest -q), including solid-preparation, stock-dilution, and API tests.
- Result after pH and pOH: 336 passed (python -m pytest -q), including pH/pOH domain and API tests.
- Result after limiting/excess reagent, yield, and equation-balancing calculators: 453 passed (python -m pytest -q), including balanced-equation validation, mole/mass unit conversions, co-limiting reagents, remaining excess quantities, theoretical products, and both API routes.
- Scope: molecular-weight formula parsing and common molar masses; mole conversions between mass, amount, and particles; molarity from amount or mass; molality from amount or mass per solvent mass; dilution solving for C1, V1, C2, or V2; concentration/volume unit conversions; calculation steps and assumptions; API request/response validation and endpoint results.
- Frontend after Calculator 4: `npm.cmd run lint`, `npx.cmd tsc --noEmit`, and `npm.cmd run build` passed.
- Frontend after Calculator 5: npm.cmd run lint, npx.cmd tsc --noEmit, and npm.cmd run build passed.
- Frontend after Calculator 7: npm.cmd run lint, npx.cmd tsc --noEmit, and npm.cmd run build passed.
- Frontend after Calculator 8: npm.cmd run lint (no warnings), npx.cmd tsc --noEmit, and npm.cmd run build passed.
- Frontend after Calculator 9: npm.cmd run lint (no warnings), npx.cmd tsc --noEmit, and npm.cmd run build passed.
- Unified calculator interface: homepage returned HTTP 200 and rendered all eleven calculator choices; `/calculators/mole` returned HTTP 307 to `/`. This is not a full interactive browser or accessibility test.
- All fifteen calculator APIs have in-process integration coverage; live local HTTP smoke checks have been run for each implemented endpoint. Dilution examples: 1.0 M stock Ã— 10 mL aliquot to 100 mL final volume â†’ 0.1 M; 2.0 M stock Ã— 5 mL aliquot to 0.5 M â†’ 20 mL final volume; invalid dilution direction â†’ HTTP 422. Unit conversion check: 1000 mM, 10 ÂµL to 100 ÂµL â†’ 100 mM. H2O molar mass = 18.015 g/mol; 18.015 g H2O = 1 mol; 0.1 mol in 0.5 L = 0.2 mol/L; 5.844 g NaCl in 0.5 L = approximately 0.19999 mol/L using the current RDKit atomic weights.
- Local smoke test: frontend returned HTTP 200 at http://127.0.0.1:3000; API health and a Ca(OH)2 calculation succeeded at http://127.0.0.1:8000; CORS preflight for localhost:3000 succeeded.
- Not yet verified: automated real-browser interaction, deployment, production CORS configuration, and a pinned authoritative atomic-weight dataset.

## Dilution calculator validation
- Supports solving one missing variable among initial concentration (C1), initial aliquot volume (V1), final concentration (C2), and final total solution volume (V2).
- Concentration units: M, mM, uM, nM. Volume units: L, mL, uL. C1/C2 share a selected unit; V1/V2 share a selected unit.
- Internally normalizes to mol/L and L; records the three input-unit conversions in the calculation steps and returns the solved value in the selected display unit, dilution factor, estimated solvent volume V2 âˆ’ V1, and limitations.
- Tests cover all four unknowns, unit conversions, no-net-dilution equality, invalid/missing values, incompatible selections, dilution constraints, numeric overflow, and API validation.
- Assumes the same solute is conserved without reaction, precipitation, adsorption, or loss. V2 is final total solution volume; V2 âˆ’ V1 is an ideal solvent-addition estimate.
- Scientific reference sign-off and browser/accessibility review remain pending.

## Molality calculator validation
- Supports amount-based input in umol/mmol/mol and mass-based input in mg/g/kg with a supported solute formula; solvent mass is accepted in mg, g, or kg.
- Calculates molality as amount of solute divided by mass of solvent in kilograms and returns mol/kg and mmol/kg, with calculation steps, source, and limitations.
- Domain and API tests cover amount and mass pathways, unit conversions, known-answer examples, malformed formulas, incompatible units, missing formula, non-positive/non-finite values, and unexpected request fields.
- Mass-based results reuse the molecular-weight engine and inherit its unpinned RDKit representative atomic-weight limitation.
- The denominator is solvent mass alone, not total solution mass. The tool does not model solubility, reaction, dissociation, precipitation, or mixed-solvent speciation.
- Definition and unit cross-checked against IUPAC Gold Book M03970 and NIST Guide to the SI section 8.6.8; see docs/MOLALITY_CALCULATOR_SPEC.md.

## Molarity calculator validation
- Supports amount-based input in umol/mmol/mol and mass-based input in mg/g/kg with a supported solute formula; solution volume is accepted in mL or L.
- Calculates c = n/V and returns both mol/L (M) and mmol/L (mM), with calculation steps, source, and limitations.
- Domain and API tests cover amount and mass pathways, unit conversions, known-answer examples, malformed formulas, incompatible units, missing formula, non-positive/non-finite values, and unexpected request fields.
- Mass-based results reuse the molecular-weight engine and inherit its unpinned RDKit representative atomic-weight limitation.
- The input volume is explicitly the final solution volume; the tool does not model volume change on dissolution or non-ideal solution behavior.

## Mole calculator validation
- Domain/API coverage includes mass-to-moles, moles-to-mass, particles-to-moles, moles-to-particles, mg/g/kg conversions, umol/mmol/mol conversions, positive/finite checks, whole-number particle input, missing formula, incompatible units, and invalid formulas.
- Reference constant: Avogadro constant = exactly 6.02214076 Ã— 10^23 mol^-1, as defined by BIPM. See docs/MOLE_CALCULATOR_SPEC.md.
- The four standard conversion cases passed both in-process API tests and a live local HTTP smoke test.
- Mass-conversion precision remains dependent on the unpinned molecular-weight atomic-weight dataset.

## Percentage concentration calculator validation
- Supports % w/w (solute mass / total solution mass), % w/v (solute mass / final solution volume), and % v/v (solute volume / final solution volume).
- Normalizes mass to grams and volume to mL; does not infer density or convert mass to volume.
- Unit/API tests cover all three definitions, common known-answer examples, compatible and incompatible units, invalid values, and impossible solute-to-total ratios for w/w and v/v.
- Live smoke checks: 10 g in 100 g solution = 10% w/w; 5 g in 100 mL solution = 5% w/v; 10 mL in 100 mL solution = 10% v/v; impossible w/w ratio returned HTTP 422. Homepage returned HTTP 200 and rendered Calculator 07.
- The denominator is total solution mass or final total solution volume, not solvent quantity. % w/v is not capped at 100%.

## Required test layers
### 1. Scientific unit tests
- Test each formula against independently calculated, documented reference examples.
- Test dimensional consistency and unit conversions.
- Test zero, negative, missing, non-finite, and out-of-range inputs where applicable.
- Test significant figures and rounding independently from internal numerical precision.
- Verify limiting cases and conservation relationships where scientifically applicable.
- Test invalid chemical equations, malformed structures, and incompatible units.

### 2. API tests
- Validate request and response schemas.
- Test missing fields, wrong types, invalid units, and boundary values.
- Confirm errors are structured and do not expose stack traces or secrets.
- Confirm route handlers call domain services rather than duplicating calculations.

### 3. Frontend tests
- Verify forms, unit selectors, validation messages, result explanations, and downloads.
- Check keyboard access, responsive layout, and clear scientific labels.
- Ensure displayed values and units match API responses.

### 4. Integration tests
- Exercise complete browser/API/calculation workflows.
- Test CSV/XLSX upload parsing and malformed-file rejection where supported.
- Confirm exports preserve values, units, and provenance.
- Test cleanup of temporary uploaded and generated files.

### 5. Scientific validation
Every calculator must have a documented validation record containing the reference, example inputs, expected outputs, tolerances, units, assumptions, and test result. A passing software test is not proof that a scientific formula is correct.

## NLO-GJF validation requirements
Before integration, preserve the current successful baseline. Add checks for optimization convergence status, finite dynamic frequency, coordinate validity, safe unique filenames, and file-write behavior. Verify Gaussian route syntax and calculation semantics against authoritative documentation and real output files. Existing text assertions alone are not scientific validation.

## Reporting
Record environment versions, exact commands, test counts, pass/fail/skip results, and unresolved warnings. Never mark a feature complete until its relevant tests have run and results have been inspected.


## Normality calculator validation
- Supports amount-based input (umol/mmol/mol) and mass-based input (mg/g/kg plus formula), manual positive n-factor, and final solution volume (mL/L).
- Calculates molarity and normality using N = M Ã— n-factor; returns eq/L and meq/L with calculation steps.
- Tests cover known examples, unit conversions, fractional n-factor, formula errors, invalid/nonfinite values, and API validation.
- The n-factor is reaction-dependent and remains the user's responsibility; automatic reaction balancing and n-factor inference are out of scope.


## Normality calculator validation
- Supports amount-based input (umol/mmol/mol) and mass-based input (mg/g/kg plus formula), manual positive n-factor, and final solution volume (mL/L).
- Calculates molarity and normality using N = M Ã— n-factor; returns eq/L and meq/L with calculation steps.
- Tests cover known examples, unit conversions, fractional n-factor, formula errors, invalid/non-finite values, and API validation.
- Live smoke checks: amount path returned 0.2 eq/L for 0.1 mol, n-factor 2, and 1 L; mass path returned approximately 0.099995 eq/L for 5.844 g NaCl, n-factor 1, and 1 L; invalid zero n-factor returned HTTP 422. Homepage returned HTTP 200 and rendered Calculator 06.
- Frontend ESLint, TypeScript check, and optimized production build passed.
- The n-factor is reaction-dependent and remains the user's responsibility; automatic reaction balancing and n-factor inference are out of scope.



## Percentage concentration calculator validation
- Supports % w/w (solute mass / total solution mass), % w/v (solute mass / final solution volume), and % v/v (solute volume / final solution volume).
- Explicitly normalizes mass to grams and volume to mL; does not infer density or convert mass to volume.
- Tests cover known examples, all three definitions, compatible/incompatible units, unit conversions, invalid values, and impossible solute-to-total ratios for w/w and v/v.
- The denominator is total solution mass or final total solution volume, not solvent quantity. % w/v is not artificially capped at 100%.
- Full Python suite and frontend lint/type/build checks passed after subsequent calculator integrations.


## Mole fraction calculator validation
- Supports 2–20 named components in the API and 2–10 in the current frontend.
- Converts mol, mmol, and umol to mol before computing each x_i = n_i / sum(n_j).
- Tests cover equal binary mixtures, unequal binary mixtures, multicomponent mixtures, unit-scale invariance, fraction sum, duplicate/blank names, unsupported units, nonpositive/nonfinite/boolean amounts, and API schema validation.
- Live smoke checks: 3 mol + 1 mol returned 0.75 and 0.25; 1 mol + 500 mmol + 250000 umol returned 4/7, 2/7, and 1/7; a one-component request returned HTTP 422. Homepage returned HTTP 200 and rendered Calculator 08.
- All components in the mixture must be supplied; omitted components cause the reported fractions to be normalized only over the entered subset.


## PPM and PPB calculator validation
- Mass-fraction basis: ppm = mass fraction × 10^6 (mg/kg); ppb = mass fraction × 10^9 (ug/kg).
- Mass/volume basis reports mg/L and ug/L only. Density is required to convert to mass-fraction ppm/ppb; no density assumption is made.
- Tests cover 1 mg/kg = 1 ppm, 1 ug/kg = 1 ppb, mass and volume unit conversions, invalid basis/unit combinations, nonpositive/nonfinite/boolean inputs, solute mass greater than total sample mass, and API validation.
- Live smoke checks: 1 mg/kg returned 1 ppm and 1000 ppb; 1 ug/kg returned 0.001 ppm and 1 ppb; 0.5 g in 2 kg returned 250 ppm and 250000 ppb; 5 mg in 2 L returned 2.5 mg/L and 2500 ug/L without labelling these as ppm/ppb; solute mass greater than sample mass returned HTTP 422. Homepage returned HTTP 200 and rendered Calculator 09.
- Frontend ESLint, TypeScript check, and optimized production build passed.


## Mass concentration calculator validation
- Supports solute mass inputs in ng, ug, mg, g, or kg and final total solution volume in uL, mL, or L.
- Canonical result is g/L; equivalent outputs include mg/L, ug/L, kg/m3, mg/mL, ug/mL, and g/mL.
- Tests cover known-answer unit equivalences, cross-unit combinations, invalid and non-finite values, boolean rejection, unit validation, numeric underflow/overflow, and API extra-field rejection.
- The denominator is final total solution volume. The tool does not infer density, molarity, mass fraction, ppm, or ppb.
- Calculator 10 domain and API tests are included in the 270-pass full suite. Frontend lint, TypeScript checking, and optimized production build passed.

- Live Calculator 10 smoke check: 5 mg in 2 mL returned 2.5 g/L, 2500 mg/L, 2,500,000 ug/L, 2.5 kg/m3, 2.5 mg/mL, 2500 ug/mL, and 0.0025 g/mL. API health returned ok; homepage returned HTTP 200 and included Calculator 10.


## Solution preparation calculator validation
- Solid-solute workflow accepts a chemical formula, target molarity (M, mM, or uM), and final volume (mL or L); calculates n = c × V and m = n × molar mass.
- Stock-dilution workflow accepts stock concentration, target concentration, and final volume; calculates the stock aliquot using C1V1 = C2V2.
- Unit tests cover known NaCl preparation, mM/uM conversions, stock dilution with mixed units, equal stock/target concentration, invalid and missing inputs, unsupported units, stock concentration below target, and incompatible mode-specific fields.
- Live smoke checks: 0.1 M NaCl in 1 L returned 0.1 mol and 5.8443 g required mass; 0.1 M in 100 mL from 1.0 M stock returned 10.0 mL stock and 0.09 L ideal volume difference; stock weaker than target returned HTTP 422. API health returned ok; homepage returned HTTP 200 and rendered Calculator 11.
- Preparation instructions emphasize making up to the final total volume. For dilution, V2 − V1 is only an ideal volume-difference estimate; users should make up to the final mark.
- Mass calculation inherits the supported-formula and representative atomic-weight limitations of the molecular-weight engine. Purity, assay, hydration-state, and degradation corrections are not applied.
- Full Python suite: 297 passed. Frontend ESLint, TypeScript check, and optimized production build passed.


## Calculator category navigation verification
- The category selector presents Solution Chemistry (nine existing calculators), Acid-Base Chemistry (pH and pOH), and Stoichiometry (molecular weight / molar mass and mole conversions).
- The nine Solution Chemistry panels and both Stoichiometry panels reuse their existing calculator state, API calls, and result components.
- Verification after the navigation-only change: 297 Python tests passed; frontend ESLint passed; TypeScript check passed; optimized Next.js production build passed; homepage returned HTTP 200 and the nine Solution Chemistry calculator labels plus category labels were present in rendered HTML.
- The Acid-Base category now exposes separate pH and pOH calculator cards and calculation panels. Stoichiometry tools appear after selecting that category; they are not part of the initial Solution Chemistry listing.
- No backend code, scientific formulas, schemas, or API routes were modified.


## pH and pOH calculator validation
- Full Python suite after implementation: 336 passed. Frontend ESLint, TypeScript check, and optimized Next.js production build passed.
- Live HTTP smoke checks: [H+] = 1e-3 M returned pH 3.0; [OH-] = 1e-6 M returned pOH 6.0; zero concentration was rejected with HTTP 422. Homepage returned HTTP 200.
- pH is calculated from hydrogen-ion concentration [H+] using pH = -log10([H+]); pOH is calculated independently from hydroxide-ion concentration [OH-] using pOH = -log10([OH-]).
- Accepted input units: M, mM, uM, and nM; internal concentration is normalized to mol/L.
- Domain and API tests cover 1e-3 M and 1e-7 M known values, equivalent concentration units, positive/finite validation, unsupported units, extra fields, and activity/temperature notes.
- The tools do not assume pH + pOH = 14; pKw is temperature- and condition-dependent.
- Concentration is used as an approximation to activity. No activity coefficient, temperature, ionic strength, or electrode correction is applied.


## Hydrogen- and hydroxide-ion concentration calculator validation
- Full Python suite after implementation: 371 passed. Frontend ESLint, TypeScript check, and optimized Next.js production build passed.
- Live HTTP smoke checks: pH = 3 returned [H+] = 0.001 mol/L; pOH = 7 returned [OH-] = 1e-7 mol/L; pH = 10000 was rejected with HTTP 422. Homepage returned HTTP 200 and both tools appeared in the production JavaScript bundle.
- Hydrogen-ion concentration is estimated from pH using [H+] = 10^(-pH); hydroxide-ion concentration is estimated from pOH using [OH-] = 10^(-pOH).
- Both return mol/L, mmol/L, umol/L, and nmol/L. Inputs must be finite numeric pH/pOH values; no arbitrary 0?14 restriction is applied.
- Unit tests cover pH/pOH 0, 1, 3, 7, 14, and -1, nonnumeric/nonfinite values, and numeric overflow/underflow. API tests cover known values, response units, extra fields, and invalid ranges.
- The calculation estimates concentration from thermodynamic pH/pOH by assuming activity coefficient approximately 1. Ionic strength, solvent, temperature, and activity coefficients are not modeled.
- The tools do not infer pH from pOH or assume pH + pOH = 14.



## Strong and weak acid/base calculator validation
- Domain and API tests cover monoprotic strong acid/base stoichiometry, concentration-unit conversion, exact weak equilibrium examples, high-dissociation behavior, invalid values, and API validation.
- The weak-calculator API response is checked for explicit polyprotic, buffer, and mixture limitations.
- Latest full Python suite: 392 passed (1 Starlette/httpx deprecation warning from the installed test-client stack).
- Frontend verification: npm.cmd run lint, npx.cmd tsc --noEmit, and npm.cmd run build all passed.
- Live HTTP smoke checks: 0.1 M monoprotic strong acid returned pH 1.0; 0.1 M weak acid with Ka = 1.8e-5 returned pH 2.875277 and [H+] = 0.00133267 M. API response included the polyprotic, buffer, and mixture limitations. Homepage returned HTTP 200.
- Full Python suite: 392 passed; one installed Starlette/httpx deprecation warning.


## Buffer preparation calculator validation
- Unit tests cover acidic/basic conjugate pairs, pH = pKa equal-component composition, tenfold ratio, concentration/volume conversions, amount conservation, optional mass calculations, invalid values and limitation/instruction content.
- API tests cover acidic/basic responses, optional mass outputs, incomplete molar-mass pairs and extra-field rejection.
- Latest full Python suite: 408 passed (one installed Starlette/httpx deprecation warning).
- Frontend verification: npm.cmd run lint, npx.cmd tsc --noEmit, and npm.cmd run build all passed.
- Live API checks: at pH = pKa the acidic buffer returned a 1:1 conjugate pair and 0.05 mol of each component for 0.1 M total concentration / 1 L; basic buffer with optional molar masses returned mass outputs; incomplete molar-mass pair was rejected with HTTP 422.
- Production homepage returned HTTP 200, displays Category 02 | 7 tools, and the built JavaScript bundle contains the buffer-preparation calculator.

## Limiting reagent and excess reagent validation
- Two separate API endpoints share one domain engine; each accepts an already-balanced equation and exactly one amount for every reactant.
- Reactant quantities support mol, mmol, g, and mg. Mass-to-mole conversions reuse the shared RDKit-based molecular-weight engine.
- Tests cover atom-balance validation, hydrogen/oxygen limiting-reagent examples, co-limiting ratios, excess reactant moles and mass, theoretical product amounts, mixed units, duplicate/missing/mismatched reactants, invalid equations, and API extra-field rejection.
- Reference example: 2H2 + O2 -> 2H2O with 4 mol H2 and 1 mol O2 gives O2 as limiting, 2 mol theoretical H2O, and 2 mol H2 remaining.
- Full Python suite: 429 passed (one existing Starlette/httpx deprecation warning).
- Frontend ESLint, TypeScript check, and optimized production build passed.
- Equation balancing is not performed; only neutral formulas supported by the shared formula parser are accepted. Theoretical product quantities are not experimental yields.

## Theoretical yield, percentage yield, and equation balancing validation
- Theoretical yield reuses the balanced-equation limiting-reagent engine and reports the selected product's theoretical moles and mass.
- Percentage yield converts the actual product quantity (mol, mmol, g, or mg) to moles and calculates actual/theoretical × 100. Values above 100% are not clipped.
- Equation balancing uses exact rational row reduction to find a unique one-dimensional positive solution, reduces coefficients to the smallest integers, and verifies each element's atom count on both sides.
- Known balancing examples include H2 + O2 -> H2O; Fe + O2 -> Fe2O3; C2H6 + O2 -> CO2 + H2O; Al + HCl -> AlCl3 + H2; and NaOH + H2SO4 -> Na2SO4 + H2O.
- Full Python suite: 453 passed (one existing Starlette/httpx deprecation warning).
- Frontend ESLint, TypeScript check, and optimized production build passed.
- Limitations: supplied species must be correct; no reaction-product prediction, ionic-charge balancing, electron bookkeeping, or redox half-reaction balancing.


## Reactant and Product Mass (Mass-to-Mass) calculator validation
- Domain/API tests cover calcium carbonate decomposition and hydrogen combustion reference calculations, mg/g/kg equivalence, equation atom-balance rejection, basis formula matching, positive finite mass validation, supported units, and API extra-field rejection.
- Reference example: 10.0 g CaCO3 -> CaO + CO2 gives approximately 5.60 g CaO and 4.40 g CO2 using the shared molar-mass values.
- The calculator assumes all other reactants are present in the exact stoichiometric quantities required; it does not calculate a limiting reagent or actual yield.
- Targeted verification: 15 tests passed. Full Python suite: 468 passed (one existing Starlette/httpx deprecation warning). Frontend ESLint, TypeScript check, and optimized production build passed. Live API smoke test for 10 g CaCO3 returned approximately 5.6029 g CaO and 4.3971 g CO2; homepage returned HTTP 200 and the production JavaScript bundle contains the calculator label.


## Titration category validation
- Unit tests cover theoretical equivalence volume, below/at/above-equivalence classification, molarity from amount and volume, normality from a supplied n-factor, equivalent weight, endpoint bias/error, unknown concentration, and strong-/weak-acid titration curves.
- API integration tests verify all seven titration paths through the FastAPI OpenAPI route map and reject an invalid weak-acid Ka input with HTTP 422.
- Reference cases include 25.0 mL 0.100 M monoprotic acid titrated with 0.100 M base (25.0 mL equivalence); 2.00 mmol in 100.0 mL (0.0200 M); 0.100 M with n=2 (0.200 eq/L); H2SO4 with n=2 (~49.039 g/eq); and 25.1 mL observed vs 25.0 mL theoretical endpoint (+0.4%).
- Curve models assume ideal aqueous solutions at 25 °C and Kw = 1.0 × 10^-14. Weak-acid model is monoprotic; activities, ionic strength, indicator transitions, electrode response, and non-ideal effects are not represented.
- Targeted titration tests: 22 passed. Full Python suite: 490 passed (one existing Starlette/httpx deprecation warning).
- Frontend ESLint, TypeScript check, and optimized production build passed.


## Spectroscopy Studio test record (2026-12-13)
- Unit tests: upload and original-byte preservation, numeric-column detection, UV-Visible lambda-max and peak candidate, processing non-destructiveness, unsupported/empty file rejection, Beer–Lambert linear regression known-answer case, and invalid calibration input.
- Integration tests: multipart CSV upload, analysis endpoint, lambda-max response, Beer–Lambert unknown concentration, and invalid extension rejection.
- Targeted result after tolerance correction: 8 passed; one Starlette/httpx deprecation warning from the existing TestClient dependency stack.
- Frontend route compilation initially passed for /, /calculators, /calculators/mole, and /spectroscopy. Final checks after overlay/chart refinements are pending.
- Scientific limits: software tests do not validate instrument-specific data conventions or establish chemical identity from peak suggestions.


## Final spectroscopy verification update (2026-12-13)
- Targeted spectroscopy tests: 10 passed, including CSV, whitespace-delimited TXT, and XLSX ingestion.
- Full Python regression suite: 500 passed; one existing Starlette/httpx TestClient deprecation warning.
- Final frontend checks: ESLint passed without warnings; TypeScript check passed; optimized Next.js production build passed and generated /, /calculators, /calculators/mole, and /spectroscopy.
- Live local HTTP smoke checks: homepage, calculator workspace, spectroscopy workspace, backend health, and API docs each returned HTTP 200.
