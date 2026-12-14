# Project Status

## Current phase
**Release 1 implementation — twenty-three calculator tools integrated across Python, FastAPI, and the shared Next.js workspace, including theoretical yield, percentage yield, and chemical equation balancing under Stoichiometry.**

## Approved decisions
- [x] Frontend: Next.js + React + TypeScript.
- [x] Backend: FastAPI + Python.
- [x] Priority: complete Release 1 (ChemVerse Essentials) first.
- [x] Preserve the current src-based ChemVerse project structure.
- [x] Keep the existing NLO-GJF Generator separate until integration is validated.
- [x] User approved starting the first Release 1 calculator on 2026-12-10.
- [x] User explicitly authorized the second Release 1 calculator (mole calculator) on 2026-12-10.
- [x] User authorized the next Release 1 calculator and integration into the existing workspace (molarity) on 2026-12-10.
- [x] User authorized Calculator 04 (dilution) and integration into the existing workspace on 2026-12-10.
- [x] User authorized Calculator 05 (molality) and integration into the existing workspace on 2026-12-10.
- [x] User authorized Calculator 06 (normality) with a manually supplied n-factor and Calculator 07 (percentage concentration) on 2026-12-10.
- [x] User authorized Calculator 08 (mole fraction) and Calculator 09 (PPM/PPB) on 2026-12-10.
- [x] User explicitly authorized a separate Calculator 10 (Mass Concentration) on 2026-12-10.
- [x] User authorized Calculator 11 (Solution Preparation) on 2026-12-10.
- [x] User authorized the pH and pOH calculators under Acid-Base Chemistry on 2026-12-10.

## Verified project state
- [x] Project root verified at C:\Desktop\ChemVerse.
- [x] Baseline project documentation and initial directory structure exist.
- [x] Existing NLO-GJF Generator inspected at C:\Desktop\NLO-GJF-GENERATOR.
- [x] Release 1 plan and NLO-GJF audit report drafted.
- [x] Node.js 24.22.2, npm.cmd 11.19.1, and Git 2.55.0 are available.
- [x] npm.cmd and npx.cmd work; PowerShell npm.ps1/npx.ps1 execution is blocked by the current script policy, so no policy change is needed for command-line use.
- [x] First calculator domain engine created at src/modules/chemistry_calculators/molecular_weight.py.
- [x] Molecular-weight specification and unit tests created.
- [x] 24 molecular-weight unit tests pass in the existing research environment.
- [x] FastAPI 0.166.0 and Pydantic 2.14.4 installed in the existing research Conda environment; Uvicorn 0.55.0 reused.
- [x] Next.js 16.5.1 + React 19.3.1 + TypeScript + Tailwind frontend scaffolded in src/frontend; npm dependencies and package-lock.json created.
- [x] Molecular-weight FastAPI endpoint and Pydantic request/response schemas implemented.
- [x] Molecular-weight Next.js form, examples, result breakdown, calculation steps, and scientific notes implemented.
- [x] Mole calculator implemented as a separate domain module, API schema/endpoint, and Next.js route at /calculators/mole.
- [x] Mole calculator supports mass↔moles and particles↔moles, explicit mass/amount units, formula-derived molar mass, and the exact SI Avogadro constant.
- [x] Mole calculator includes positive/finite input validation, whole-number particle-count validation, calculation steps, provenance, and limitations.
- [x] Molarity calculator implemented in src/modules/chemistry_calculators/molarity_calculator.py for amount-based and mass-based inputs, returning mol/L and mmol/L.
- [x] Molarity FastAPI endpoint and Pydantic request/response schemas implemented at /api/v1/calculators/molarity.
- [x] Molarity form and result panel integrated as Calculator 03 in the combined Next.js workspace.
- [x] Dilution calculator implemented in src/modules/chemistry_calculators/dilution_calculator.py; supports solving C1, V1, C2, or V2 using C1V1 = C2V2.
- [x] Dilution API schema and endpoint implemented at /api/v1/calculators/dilution.
- [x] Dilution form and result panel integrated as Calculator 04 in the combined Next.js workspace.
- [x] Molality calculator implemented in src/modules/chemistry_calculators/molality_calculator.py for amount-based and mass-based inputs, returning mol/kg and mmol/kg.
- [x] Molality FastAPI endpoint and Pydantic request/response schemas implemented at /api/v1/calculators/molality.
- [x] Molality form and result panel integrated as Calculator 05 in the combined Next.js workspace.
- [x] Added docs/DILUTION_CALCULATOR_SPEC.md plus domain and API integration tests.
- [x] Added docs/MOLARITY_CALCULATOR_SPEC.md plus domain and API integration tests.
- [x] Added docs/MOLALITY_CALCULATOR_SPEC.md plus domain and API integration tests; definition and unit cross-checked against IUPAC Gold Book and NIST Guide to the SI.
- [x] Combined all thirteen calculators into one ChemVerse calculator workspace at the homepage, with selectable calculator panels and shared layout.
- [x] Preserved /calculators/mole as a redirect alias to the unified workspace; all fifteen backend API endpoints remain separate and reusable.
- [x] Post-molarity local smoke tests passed for the first three calculator APIs; post-dilution smoke tests also passed for the dilution API and four-panel homepage; molality in-process API tests now pass.
- [x] 69 Python tests passed after adding the mole calculator; 94 Python tests passed after adding molarity; 124 Python tests passed after adding dilution; 150 Python tests passed after adding molality; 171 Python tests passed after adding normality; 195 Python tests passed after adding percentage concentration; 219 Python tests passed after adding mole fraction; 242 Python tests passed after adding PPM/PPB; 270 passed after Calculator 10 (Mass Concentration); 297 passed after Calculator 11 (Solution Preparation); 336 passed after pH and pOH; 371 passed after the two ion-concentration tools.
- [x] Frontend ESLint, TypeScript check, and optimized production build passed after dilution integration and again after molality integration.
- [x] Live smoke test verified all four mole-conversion API operations and the former /calculators/mole frontend route before unification.
- [x] Post-dilution homepage returned HTTP 200 and rendered Calculator 04; live API smoke tests verified C2, V2, unit conversion, and HTTP 422 for an invalid dilution.
- [ ] Full browser interaction, keyboard-accessibility, and responsive-layout review remain pending.
- [x] Molecular-weight, mole, and molarity endpoints passed in-process integration tests and live local HTTP smoke tests; dilution endpoint also passed integration and live local HTTP checks.
- [x] Dilution domain and API integration tests pass; live local HTTP smoke checks also pass.
- [x] Dependency manifests and development setup guide created.
- [x] Created a pre-molarity implementation backup at docs/backup-before-molarity-calculator-2026-12-10/ (41 files copied).
- [x] Created a pre-dilution implementation backup at docs/backup-before-dilution-calculator-2026-12-10/ (52 files copied).
- [x] Created a pre-molality implementation backup at docs/backup-before-molality-calculator-2026-12-10/ (77 files copied).
- [x] Created a selective pre-percentage-concentration backup at docs/backup-before-percentage-concentration-2026-12-10/ (84 files copied).
- [x] Created a selective pre-mole-fraction backup at docs/backup-before-mole-fraction-2026-12-10/ (92 files copied).
- [x] Created a selective pre-PPM/PPB backup at docs/backup-before-ppm-ppb-2026-12-10/ (100 files copied).
- [x] Created a selective pre-mole-fraction backup at docs/backup-before-mole-fraction-2026-12-10/ (92 files copied).
- [x] Created a selective pre-PPM/PPB backup at docs/backup-before-ppm-ppb-2026-12-10/ (100 files copied).
- [ ] Git repository not initialized; pre-implementation, pre-mole-calculator, pre-combined-interface, pre-molarity, and pre-dilution and pre-normality backups are saved under docs/backup-before-molecular-weight-2026-12-10/, docs/backup-before-mole-calculator-2026-12-10/, docs/backup-before-combined-calculators-2026-12-10/, docs/backup-before-molarity-calculator-2026-12-10/, and docs/backup-before-dilution-calculator-2026-12-10/ and docs/backup-before-normality-calculator-2026-12-10/.
- [x] No Jupyter extensions were installed or changed.

## NLO-GJF audit status
- Existing Streamlit UI, three scientific modules, requirements file, and three test files inspected.
- 18 existing test functions identified and successfully executed in a temporary audit copy: 18 passed.
- Python syntax compilation for app.py and all three modules passed in the temporary copy.
- Existing Conda environment found at C:\Users\aniqa\miniconda3\envs\research (Python 3.11.15).
- Scientific Gaussian route templates have not been validated against Gaussian documentation or successful Gaussian output files.
- Original NLO-GJF source and generated files were not modified.

See docs/NLO_GJF_AUDIT.md.

## Next implementation gates
1. Independently review and pin the production atomic-weight dataset against authoritative CIAAW data; mass-based calculations in the molecular-weight, mole, molarity, and molality tools inherit this dependency.
2. Complete scientific and UX acceptance reviews for all thirteen calculators, including display precision, formula coverage, final-volume and solvent-mass semantics, dilution assumptions, and input behavior.
3. Add browser-level interaction tests and accessibility/responsive checks; the latest build checks are not full browser automation tests.
4. Add controlled CSV/PDF result export only after result provenance and rounding behavior are specified.
5. Next planned Release 1 work may extend Stoichiometry or other calculator categories; do not start the next tool until explicitly authorized.

## Safety and quality gate
No working source files are to be overwritten or moved without inspection and a recoverable backup. Scientific features must have formula references, unit tests, edge-case tests, and independent known-answer validation before being marked complete.


## Calculator 06 — Normality (implemented and verified)
- [x] Normality domain engine added for amount-based and mass-based inputs using a manually entered reaction n-factor.
- [x] FastAPI schema and POST /api/v1/calculators/normality route added.
- [x] Unit and API integration tests added.
- [x] Frontend panel and result display integrated as Calculator 06.
- [x] Scientific specification added; reaction-dependent n-factor is never inferred automatically.
- [x] Complete Python suite, frontend lint/type/build, and live API/homepage smoke tests passed.


## Calculator 07 — Percentage concentration (implemented and verified)
- [x] Domain engine added for % w/w, % w/v, and % v/v with explicit unit conversions.
- [x] FastAPI schema and POST /api/v1/calculators/percentage-concentration route added.
- [x] Unit and API integration tests added.
- [x] Frontend panel and result display integrated as Calculator 07.
- [x] Scientific specification added, including total-solution denominator semantics and limitations.
- [x] Complete Python suite (195 passed), frontend lint/type/build, and live API/homepage smoke tests passed.


## Calculator 08 — Mole fraction (implemented and verified)
- [x] Domain engine added for 2–20 named components with mol, mmol, and umol inputs.
- [x] FastAPI schema and POST /api/v1/calculators/mole-fraction route added.
- [x] Unit and API integration tests added.
- [x] Frontend panel added with 2–10 component rows and add/remove controls.
- [x] Scientific specification added with normalization assumptions and limitations.
- [x] Complete Python suite (219 passed), frontend lint/type/build, and live API/homepage smoke tests passed.


## Calculator 09 — PPM and PPB (implemented and verified)
- [x] Domain engine added for mass-fraction ppm/ppb and explicit mass/volume mg/L and ug/L.
- [x] FastAPI schema and POST /api/v1/calculators/ppm-ppb route added.
- [x] Unit and API integration tests added.
- [x] Frontend panel added with explicit basis selector and result display.
- [x] Scientific specification added, including density requirement for mass/volume-to-mass-fraction conversion.
- [x] Complete Python suite (242 passed), frontend lint/type/build, and live API/homepage smoke tests passed.


## Calculator 10 — Mass concentration (implemented and verified)
- [x] Independent domain engine added for solute mass divided by final total solution volume.
- [x] FastAPI schema and POST /api/v1/calculators/mass-concentration route added.
- [x] Unit tests and API integration tests added; full Python suite reports 270 passed.
- [x] Separate frontend panel and equivalent-unit result display integrated as Calculator 10.
- [x] Scientific specification added, distinguishing mass concentration from molarity, mass fraction, ppm, and ppb.
- [x] Frontend ESLint, TypeScript check, and optimized production build passed.
- [x] Live API smoke check: 5 mg in 2 mL returned 2.5 g/L, 2500 mg/L, 2.5 mg/mL, and consistent equivalent units; API health returned ok and homepage returned HTTP 200 with Calculator 10 rendered.

## Calculator 11 — Solution preparation (implemented)
- [x] Domain engine supports solid-solute preparation from formula and stock-solution dilution.
- [x] FastAPI schema and POST /api/v1/calculators/solution-preparation endpoint added.
- [x] Unit and API integration tests added; full Python suite reports 297 passed.
- [x] Separate Calculator 11 UI supports solid and stock workflows with result and preparation instructions.
- [x] Scientific specification documents equations, final-volume handling, and limitations.
- [x] Frontend ESLint, TypeScript check, and optimized production build passed.
- [x] Live smoke checks: 0.1 M NaCl in 1 L required 5.8443 g; 0.1 M in 100 mL from 1.0 M stock required 10.0 mL stock; weaker stock returned HTTP 422; API health ok and homepage HTTP 200 with Calculator 11 rendered.

- [x] Created pre-Calculator 11 backup at docs/backup-before-solution-preparation-20261210-171931/ (11 source, route, schema, UI, and documentation files copied).


## Chemistry calculator categories ? navigation reorganization
- [x] Grouped the nine existing solution calculators under **Solution Chemistry**: molarity, molality, normality, dilution, percentage concentration, mole fraction, PPM/PPB, mass concentration, and solution preparation.
- [x] Added **Acid-Base Chemistry** as the second category placeholder for future calculator development; no acid?base calculator is claimed as implemented.
- [x] Added **Stoichiometry** as the third category, containing molecular weight / molar mass and mole conversions.
- [x] Kept all pre-existing domain engines and API endpoints unchanged; this change only reorganized frontend navigation and calculator selection.
- [x] Created recoverable pre-change backup at docs/backup-before-calculator-categories-20261210-185032/.
- [x] Verification passed: frontend ESLint, TypeScript check, optimized production build, and live homepage HTTP 200/category content smoke check. Full Python suite after the subsequent pH/pOH implementation reports 336 passed.


## Acid-Base Chemistry - pH and pOH (implemented and verified)
- [x] Added independent domain functions for pH from [H+] and pOH from [OH-], with M, mM, uM, and nM inputs.
- [x] Added strict Pydantic request/response schema and separate POST /api/v1/calculators/ph and POST /api/v1/calculators/poh endpoints.
- [x] Added unit and API integration tests for known values, unit conversions, invalid inputs, and scientific notes.
- [x] Added two separate selectable calculator cards, input forms, calculation steps, and results under Acid-Base Chemistry.
- [x] Documented concentration as an approximation to activity and did not assume pH + pOH = 14 at all temperatures.
- [x] Created recoverable pre-change backup at docs/backup-before-ph-poh-calculators-20261210-190059/.
- [x] Full Python suite: 336 passed. Frontend ESLint, TypeScript check, and optimized production build passed.
- [x] Live API smoke checks: 1e-3 M [H+] returned pH 3.0; 1e-6 M [OH-] returned pOH 6.0; zero concentration returned HTTP 422. Homepage returned HTTP 200.


## Acid-Base Chemistry ? hydrogen- and hydroxide-ion concentration (implemented and verified)
- [x] Reused the existing inverse calculation functions in the acid-base domain engine.
- [x] Reused strict Pydantic schema and separate API endpoints for hydrogen-ion concentration from pH and hydroxide-ion concentration from pOH.
- [x] Added two selectable frontend cards, input forms, result displays in four concentration units, calculation steps, and scientific notes.
- [x] Added dedicated specification docs/ION_CONCENTRATION_CALCULATORS_SPEC.md.
- [x] Created pre-change backup at docs/backup-before-ion-concentration-calculators-20261210-191907/.
- [x] Full Python suite: 371 passed. Frontend ESLint, TypeScript check, and optimized Next.js production build passed.
- [x] Live API checks: pH = 3 returned [H+] = 0.001 mol/L; pOH = 7 returned [OH-] = 1e-7 mol/L; out-of-range input returned HTTP 422. Homepage returned HTTP 200 and both tool names were present in the production bundle.



## Acid-base expansion — implementation in progress
- Added Strong Acid / Base and Weak Acid / Base Equilibrium to the Acid-Base Chemistry category.
- Strong calculator assumes complete dissociation and requires user-supplied H+/OH- equivalents per formula unit.
- Weak calculator supports one monoprotic acid (Ka) or base (Kb), solved with the exact quadratic equation.
- API endpoints: /api/v1/calculators/strong-acid-base and /api/v1/calculators/weak-acid-base.
- Explicit limitations include unsupported polyprotic systems, buffers, mixtures of acids/bases, and coupled equilibria.
- Verification complete: 392 Python tests passed; frontend ESLint, TypeScript check, and optimized Next.js production build passed. Live HTTP smoke tests returned pH 1.0 for 0.1 M strong acid and pH 2.875277 for 0.1 M weak acid with Ka = 1.8e-5; the weak API response included all stated scope limitations. Homepage returned HTTP 200.


## Buffer preparation calculator — implementation
- Added Acidic and Basic Buffer Preparation under Acid-Base Chemistry (Category 02 now has 7 tools).
- Uses Henderson-Hasselbalch for one conjugate pair. Basic-buffer input requires pKa of conjugate acid BH+ (not pKb).
- Calculates pair ratio, component concentrations and mole amounts; optional paired molar-mass inputs return theoretical masses.
- API: POST /api/v1/calculators/buffer-preparation.
- Scientific notes include ideal-activity limitations, practical pH range around pKa, need for experimental pH verification, and exclusions for polyprotic/multicomponent/coupled systems and buffer-capacity calculations.
- Verification complete: 408 Python tests passed; frontend ESLint, TypeScript check and optimized Next.js production build passed. Live API checks: acidic buffer at pH = pKa returned a 1:1 pair and 0.05 mol of each component for 0.1 M / 1 L; basic buffer optional mass outputs returned expected values; incomplete molar-mass pair rejected HTTP 422. Homepage returned HTTP 200 and displays Category 02 | 7 tools; production bundle contains the buffer calculator.

- [x] User authorized two separate Stoichiometry calculators: Limiting Reagent and Excess Reagent.
- [x] Created a recoverable pre-implementation backup at docs/backup-before-stoichiometry-reagent-calculators-20261212-194053/ (nine existing source and project-document files copied).
- [x] Added shared domain engine src/modules/chemistry_calculators/stoichiometry_reagents.py, Pydantic request/response schemas, and separate FastAPI endpoints /api/v1/calculators/limiting-reagent and /api/v1/calculators/excess-reagent.
- [x] Engine requires an already balanced equation, verifies atom conservation, accepts one quantity for every reactant (mol, mmol, g, mg), calculates limiting/co-limiting reagent(s), consumed and remaining reactants, theoretical product moles and masses, and calculation steps.
- [x] Added domain and API tests plus docs/STOICHIOMETRY_REAGENT_CALCULATORS_SPEC.md.
- [x] Integrated both calculators as Stoichiometry tools 03 and 04 in the shared Next.js workspace; Category 03 now displays four tools.
- [x] Full Python suite: 429 passed (one existing Starlette/httpx deprecation warning). Frontend ESLint, TypeScript check, and optimized production build passed.

- [x] User authorized three additional Stoichiometry tools: Theoretical Yield, Percentage Yield, and Chemical Equation Balancing.
- [x] Created pre-implementation backup at docs/backup-before-yield-and-equation-balancing-20261212-195411/ (11 source, test, and project-document files copied).
- [x] Added theoretical-yield and percentage-yield domain calculations that reuse the validated balanced-equation limiting-reagent calculation.
- [x] Added exact-rational chemical equation balancing with atom-conservation verification and smallest positive integer coefficients.
- [x] Added separate API endpoints: /api/v1/calculators/theoretical-yield, /api/v1/calculators/percentage-yield, and /api/v1/calculators/balance-equation.
- [x] Added schemas, unit/API tests, and docs/STOICHIOMETRY_YIELD_AND_BALANCING_SPEC.md.
- [x] Integrated the three calculators as Stoichiometry tools 05, 06, and 07; category count now displays seven tools.
- [x] Full Python test suite: 453 passed (one existing Starlette/httpx deprecation warning). Frontend ESLint, TypeScript check, and optimized production build passed.


## Reactant and Product Mass (Mass-to-Mass Stoichiometry)
- [x] Created a pre-implementation backup at `docs/backup-before-mass-to-mass-stoichiometry-20261212-200242/` containing the affected source, test, and project-document files.
- [x] Added `src/modules/chemistry_calculators/stoichiometry_mass.py` with a dedicated mass-to-mass domain calculation reusing balanced-equation validation and the shared molecular-weight engine.
- [x] Added request/response schemas and `POST /api/v1/calculators/mass-to-mass`.
- [x] Added a frontend calculator panel and result views for required reactant masses and theoretical product masses.
- [x] Added domain and API tests and `docs/STOICHIOMETRY_MASS_TO_MASS_SPEC.md`.
- [x] Full Python regression suite: 468 passed (one existing Starlette/httpx deprecation warning). Frontend ESLint, TypeScript check, and optimized production build passed. Live HTTP smoke test returned expected CaCO3 decomposition masses; homepage returned HTTP 200 and production bundle contains the new calculator label.


## Category 04 — Titration (2026-12-13)
- [x] User authorized seven tools under a new Category 04 — Titration.
- [x] Created pre-implementation backup at docs/backup-before-titration-category-20261212-201405/.
- [x] Added seven calculation engines in src/modules/chemistry_calculators/titration_calculators.py and strict request/response schemas in src/backend/api/schemas/titration_calculators.py.
- [x] Registered seven API endpoints under /api/v1/calculators/titration/.
- [x] Added domain and API integration tests; corrected the route-registration test to inspect the public OpenAPI route map.
- [x] Added Category 04 and seven tool selectors to the shared frontend, with tool-specific JSON starter inputs, API dispatch, and structured result display.
- [x] Added docs/TITRATION_CATEGORY_SPEC.md and updated README, CHANGELOG, ARCHITECTURE, and TESTING documentation.
- [x] Targeted titration tests: 22 passed. Full Python suite: 490 passed (one existing Starlette/httpx deprecation warning).
- [x] Frontend ESLint, TypeScript check, and optimized Next.js production build passed after integration.
- [ ] Live HTTP smoke tests and browser-level interaction/responsive review remain to be completed.
- [ ] The frontend currently uses a JSON request editor with prefilled examples rather than dedicated per-field forms; this is functional but should be improved in a later explicitly authorized UI refinement.


## 2026-12-13 — Spectroscopy Studio implementation status
- [x] Created pre-change backup: docs/backup-before-spectroscopy-studio-20261213-202630/.
- [x] Preserved existing calculator workspace source by copying it to src/frontend/src/app/calculators/page.tsx; its API and calculation engines were not modified.
- [x] Replaced homepage with two primary destinations: Chemistry Calculators and Spectroscopy Studio.
- [x] Preserved all 31 calculator tools in their established four-category order at /calculators.
- [x] Added /spectroscopy with five technique selections and common upload/analysis workspace.
- [x] Added backend upload, analysis, comparison, and Beer–Lambert endpoints.
- [x] Original uploads stored byte-for-byte in data/input/spectroscopy; analysis returns separate processed arrays and an operation log.
- [x] Added test coverage for upload preservation, UV-Visible lambda-max, processing non-destructiveness, file validation, Beer–Lambert known-answer calculation, and API workflow.
- [x] Spectroscopy targeted test suite: 10 passed, including CSV, TXT, and XLSX upload coverage; one existing Starlette/httpx deprecation warning.
- [x] Final Next.js ESLint and TypeScript checks passed without warnings; optimized production build completed successfully for /, /calculators, /calculators/mole, and /spectroscopy.
- [x] Full Python regression suite: 500 passed, one existing Starlette/httpx deprecation warning. Final frontend lint, TypeScript, and production build passed.
- [ ] Browser-level interaction with user-supplied experimental files, responsive review, and visual QA remain pending; local HTTP smoke checks returned 200 for homepage, calculators, spectroscopy, backend health, and API docs.
- [ ] Scientific validation of the peak-detection settings, FTIR reference ranges, and processing behavior against instrument-specific reference datasets remains pending.
- Limitations: XLS legacy binary workbook disabled (xlrd is not installed); no automatic transmittance-percent conversion; baseline correction is linear endpoint subtraction; smoothing is moving average; peak hints are tentative; fluorescence excitation/emission and NMR 1H/13C should be uploaded as separate datasets; PDF uses browser print-to-PDF.


## 2026-12-13 — Spectroscopy Studio file management
- [x] Added an active uploaded-spectrum selector; the Analyze action now targets the selected file instead of always choosing the first upload.
- [x] Changing active files updates x/y column defaults and clears stale results/comparison plots.
- [x] Added individual Delete and confirmed Delete all controls to the upload list.
- [x] Added backend DELETE /api/v1/spectroscopy/files/{file_id}; deletion removes only the exact generated-ID source file from data/input/spectroscopy.
- [x] Added unit and API tests for targeted deletion, invalid IDs, missing files and source-file removal.
- [x] Created a recoverable checkpoint at docs/backup-before-spectroscopy-file-manager-frontend-20261213-212830/.
- [x] Frontend ESLint, TypeScript check and optimized Next.js production build passed.
- [x] Full Python regression suite: 503 passed (one existing Starlette/httpx deprecation warning).


## 2026-12-13 — Molecular Studio (Workspace 03)
- [x] Added RDKit-backed SMILES parsing, 2D SVG depictions, canonical/isomeric SMILES and molecular formula.
- [x] Added initial 3D ETKDGv3 conformer generation and explicit atom/bond coordinate output.
- [x] Added SDF, MOL and MOL2 upload; SDF/MOL structure download.
- [x] Added key descriptors and complete installed RDKit numeric descriptor registry.
- [x] Added interactive 3D viewer with drag rotation, zoom, display styles and atom labels.
- [x] Added bond lengths, bond angles and dihedral angles from conformer coordinates.
- [x] Added explicit notice that generated 3D structures are initial computational geometries, not necessarily optimized.
- [x] Added Molecular Studio as third homepage workspace and registered backend API.
- [x] Full Python regression suite: 513 passed (one existing Starlette/httpx deprecation warning).
- [x] Frontend ESLint passed without warnings after cleanup.
- [x] TypeScript check passed.
- [x] Next.js production build passed; /molecular is statically prerendered.
- [x] Backup checkpoint: docs/backup-before-molecular-studio-20261213-214659/.


## 2026-12-13 — Computational Chemistry Studio (Workspace 04)
- [x] Original Streamlit NLO-GJF Generator retained unchanged as reference/fallback.
- [x] Added ChemVerse SMILES-to-Gaussian generation with RDKit MMFF94/UFF geometry.
- [x] Added functional, basis, calculation template, charge, multiplicity, memory, processor, frequency and optional route keyword controls.
- [x] Added geometry optimization, single point, frequency, TDDFT and existing NLO static/dynamic templates.
- [x] Added CSV/XLSX batch GJF ZIP generation and row-level failures.
- [x] Added Gaussian log/out reader and ZIP batch parsing; termination status and source evidence are exposed.
- [x] Added calculated TDDFT transition extraction and comparative molecular-property table/CSV.
- [x] Added cube-file metadata inspection and browser-based interactive volumetric isosurface viewer using 3Dmol.js.
- [x] Added positive/negative isosurface phases, adjustable isovalue, molecule atom/bond overlay, camera reset and PNG export.
- [x] Cube viewer checks grid completeness and finite/nonconstant scalar values before rendering; field identity remains sourced from the user's Gaussian workflow.
- [ ] Route-specific NLO alpha/beta/gamma tensor extraction, frequency classification and unit conversion require representative Gaussian logs.
- [ ] Add HOMO/LUMO, energy, dipole, hyperpolarizability and TDDFT plot dashboards after parser validation.
- [x] Added volumetric cube isosurface viewer with 3D molecular atom overlay.
- [ ] Parsed optimized-geometry visualization remains pending.
- [x] Focused computational tests: 9 passed; full project suite: 522 passed.
- [x] Frontend ESLint, TypeScript and production build passed.
- [x] Backup checkpoint: docs/backup-before-computational-chemistry-studio-20261213-220603/.


## 2026-12-13 — Interactive Chemistry Learning (Workspace 05)
- [x] Added /learning as a fifth ChemVerse workspace, without changing existing calculator, spectroscopy, molecular or computational APIs.
- [x] Added 118-element clickable periodic table with element identity, group/period and simplified Aufbau configuration display (common Cr/Cu exceptions; heavy-element caveat).
- [x] Added adjustable proton/neutron/electron composition explorer and quantum-number reference.
- [x] Added ionic/covalent/coordinate bonding examples, hybridization reference and VSEPR geometry selector with schematic shape display.
- [x] Added first-order kinetics simulator with adjustable k, initial concentration and time, graph, concentration and half-life.
- [x] Added Q-versus-K equilibrium concept panel, temperature-dependent RT/1/T visualization and illustrative Zn/Cu electrochemical cell panel.
- [x] Added ideal strong-acid/strong-base titration control at 25 °C.
- [x] Added organic functional-group pattern hints, S_N2 storyboard, isomerism overview and link to RDKit Molecular Studio.
- [x] Added conceptual quiz with feedback and downloadable introductory notes.
- [x] Added homepage Workspace 05 card, updated metadata, CHANGELOG and docs/INTERACTIVE_CHEMISTRY_LEARNING_SPEC.md.
- [x] Frontend TypeScript, ESLint and optimized Next.js production build passed; /learning included in static route output.
- [ ] Browser interaction, responsive layout and visual QA remain pending.
- [ ] Dedicated quantum orbital renderer, true rotatable 3D VSEPR models, numerical mass-action equilibrium solver, full weak-acid/base titration, robust RDKit functional-group SMARTS and reaction mechanism animation remain future enhancements.
- Scientific limitations and educational assumptions are documented in docs/INTERACTIVE_CHEMISTRY_LEARNING_SPEC.md.
