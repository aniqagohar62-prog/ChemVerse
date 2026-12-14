# Changelog

All notable project changes will be recorded here.

## [Unreleased]

### Molecular Studio — Workspace 03
- Added an RDKit molecular informatics module for SMILES parsing, molecular formula, canonical/isomeric SMILES and 2D SVG depictions.
- Added ETKDGv3 initial 3D conformer generation with explicit hydrogens and atom/bond coordinate payloads.
- Added SDF, MOL and MOL2 structure upload support (first valid record displayed for multi-record SDF) and SDF/MOL downloads.
- Added key physicochemical/topological descriptors plus the complete numeric RDKit descriptor registry.
- Added interactive browser-based 3D rendering with drag rotation, zoom, reset, atom labels, ball-and-stick, stick and space-filling styles.
- Added bond-length, bond-angle and dihedral-angle calculations from available conformer coordinates.
- Added prominent scientific qualification that ETKDG geometries are initial conformers and are not necessarily optimized structures.
- Added /molecular frontend route, third homepage workspace card, API routes and molecular unit/integration tests.
- Created a recoverable checkpoint under docs/backup-before-molecular-studio-20261213-214659/.
- Verified 513 Python tests, frontend ESLint, TypeScript and optimized production build.


### Spectroscopy Studio file management
- Added individual deletion and a confirmed Delete all action for uploaded spectra; deletion removes the stored original file from data/input/spectroscopy.
- Added an explicit active-spectrum selector so analysis uses the chosen file rather than silently analyzing the first upload.
- Switching the active file resets the column mapping to that file's numeric columns and clears stale analysis output.
- Added DELETE /api/v1/spectroscopy/files/{file_id} with strict generated-ID validation and tests for targeted deletion and missing files.
- Created a recoverable checkpoint at docs/backup-before-spectroscopy-file-manager-frontend-20261213-212830/.
- Verified the full Python suite: 503 passed (one existing Starlette/httpx deprecation warning). Frontend ESLint, TypeScript check, and optimized production build passed.


### Molecular-weight calculator
- Implemented a standalone formula parser and molar-mass calculation engine in src/modules/chemistry_calculators/.
- Added support for element subscripts, nested parentheses, and hydrate components using middle-dot or ASCII-period notation.
- Added per-element contributions, calculation steps, atomic-weight source metadata, and explicit limitations.
- Added 24 unit tests; all pass in the existing research Conda environment.
- The standalone domain engine is now connected to the FastAPI endpoint and Next.js calculator page. No Jupyter extensions were installed.

### Molecular-weight API and frontend
- Added FastAPI application, health route, CORS development allow-list, and versioned molecular-weight endpoint.
- Added Pydantic request/response schemas and structured formula-validation errors.
- Created Next.js 16.5.1 + React 19.3.1 + TypeScript + Tailwind frontend scaffold.
- Built the molecular-weight calculator page with example formulas, result summary, element contribution table, calculation steps, and scientific limitations.
- Added pinned backend and development dependency manifests plus local run instructions.
- Verified 34 Python tests, frontend lint, TypeScript check, production build, API health/calculation, frontend HTTP response, and CORS preflight.
- Reused the existing research Conda environment; no Jupyter extensions were installed.

### Mole calculator
- Added a dedicated mole-conversion engine for mass↔moles and particles↔moles.
- Reused the molecular-weight engine for formula-based molar mass; no duplicated atomic-weight calculation logic.
- Added mg/g/kg and umol/mmol/mol conversions, exact SI Avogadro constant, calculation steps, provenance, and scientific limitations.
- Added domain and API validation, including positive finite quantities and whole-number particle-count input.
- Added the dedicated Next.js route at /calculators/mole and navigation from the molecular-weight calculator.
- Added the mole calculator specification with BIPM references and independently checked conversion examples.
- Added pytest.ini to restrict collection to the project tests directory and avoid collecting backup copies.
- Verified 69 Python tests, Python compilation, frontend lint, TypeScript, production build, and live API/UI smoke tests.

### Molarity calculator
- Added an independent molarity domain engine supporting amount-based input (umol/mmol/mol) and mass-based input (mg/g/kg plus formula), with final solution volume in mL or L.
- Implemented c = n/V and returns mol/L and mmol/L with explicit unit conversions, transparent steps, provenance, and scientific limitations.
- Reused the molecular-weight engine for mass-based molarity rather than duplicating atomic-weight logic.
- Added a versioned FastAPI endpoint, Pydantic schemas, domain tests, and API integration tests.
- Added the third selectable calculator panel to the existing combined Next.js workspace; no separate calculator page was introduced.
- Created a recoverable pre-molarity backup under docs/backup-before-molarity-calculator-2026-12-10/.
- Verified 94 Python tests, frontend ESLint, TypeScript, and optimized production build.

### Dilution calculator
- Added an independent dilution engine solving any one of C1, V1, C2, or V2 using C1V1 = C2V2.
- Added concentration units M/mM/uM/nM and volume units L/mL/uL with canonical internal conversion to mol/L and L.
- Added dilution-factor and estimated solvent-volume outputs, calculation steps, assumptions, and validation for invalid values, impossible dilution direction, and numeric range.
- Added FastAPI endpoint `/api/v1/calculators/dilution`, Pydantic schemas, unit tests, and API integration tests.
- Integrated the fourth selectable calculator panel into the existing combined Next.js workspace.
- Created a recoverable pre-dilution backup under docs/backup-before-dilution-calculator-2026-12-10/.
- Verified 124 Python tests, frontend ESLint, TypeScript, and optimized production build.

### Molality calculator
- Added an independent molality engine implementing amount of solute divided by solvent mass in kilograms.
- Supports amount-based solute input (umol/mmol/mol) and formula-derived mass-based input (mg/g/kg), plus solvent mass in mg/g/kg.
- Returns mol/kg and mmol/kg with transparent unit conversions, calculation steps, provenance, and limitations.
- Added FastAPI endpoint /api/v1/calculators/molality, Pydantic schemas, unit tests, and API integration tests.
- Integrated the fifth selectable calculator panel into the shared Next.js workspace and updated page metadata.
- Added docs/MOLALITY_CALCULATOR_SPEC.md with IUPAC Gold Book and NIST Guide to the SI references.
- Created a recoverable pre-molality backup under docs/backup-before-molality-calculator-2026-12-10/.
- Verified 150 Python tests, frontend ESLint, TypeScript, and optimized production build.

### Unified calculator workspace
- Combined molecular-weight, mole, molarity, and dilution calculators into a single homepage workspace with four selectable calculator panels.
- Preserved independent backend endpoints and domain engines; the UI dispatches to the matching API based on the selected calculator.
- Retained `/calculators/mole` as a redirect alias to the combined workspace.
- Updated global page metadata and added a recoverable backup of the pre-combination frontend pages.
- Verified ESLint, TypeScript, and optimized Next.js production build after the combined interface change.
- Verified post-molarity homepage HTTP 200 with all three calculator choices in rendered HTML; `/calculators/mole` returns HTTP 307 to `/`.
- Verified post-dilution homepage HTTP 200 with four calculator choices, live dilution API known-answer examples, unit conversion, and invalid-input HTTP 422.
- Verified live local API examples for molecular weight, mole conversion, amount-based molarity, mass-based NaCl molarity, and dilution.

### Planning and audit
- Recorded approved stack: Next.js + React + TypeScript frontend and FastAPI + Python backend.
- Recorded Release 1 (ChemVerse Essentials) as the development priority.
- Added the Release 1 planning document and NLO-GJF audit report.
- Updated architecture, project status, README, and testing guidance.
- Backed up the baseline project documents before updating them.
- Audited the existing NLO-GJF Generator; all 18 tests passed in a temporary copy using the existing Conda environment.
- Confirmed Python syntax compilation for the Streamlit application and three source modules.
- Verified Node.js, npm.cmd/npx.cmd, and Git availability for the ChemVerse setup stage.
- At the time of the initial planning/audit baseline, no application code or product module had yet been implemented.
## 2026-12-10 — Normality calculator
- Added manual reaction n-factor normality calculations for amount-based and mass-based solute inputs.
- Added FastAPI endpoint, Pydantic schemas, unit/API tests, and a frontend calculator panel.
- Explicitly documents that n-factor is reaction-dependent and is never inferred automatically.


## 2026-12-10 — Percentage concentration calculator
- Added percentage concentration engine for % w/w, % w/v, and % v/v with explicit unit normalization and validation.
- Added FastAPI endpoint, Pydantic schemas, domain/API tests, and integrated Calculator 07 into the shared Next.js workspace.
- Documented denominator semantics: total solution mass or final solution volume, not solvent quantity.


## 2026-12-10 — Mole fraction calculator
- Added multicomponent mole-fraction engine with mol, mmol, and umol normalization, validation, and sum-of-fractions check.
- Added FastAPI endpoint, Pydantic schemas, unit/API tests, and Calculator 08 frontend panel.
- Documented the requirement to enter all components present in the mixture.


## 2026-12-10 — PPM and PPB calculator
- Added mass-fraction ppm/ppb calculations and explicit mass/volume concentration results in mg/L and ug/L.
- Added FastAPI endpoint, Pydantic schemas, domain/API tests, and Calculator 09 frontend panel.
- Documented that mass/volume concentration is not converted to ppm/ppb without sample density.


## 2026-12-10 — Calculator 10: Mass concentration
- Added an independent mass-concentration domain engine for solute mass divided by final total solution volume.
- Supports ng/µg/mg/g/kg solute mass and µL/mL/L final solution volume.
- Returns equivalent g/L, mg/L, µg/L, kg/m³, mg/mL, µg/mL, and g/mL values with transparent calculation steps and scientific limitations.
- Added FastAPI endpoint /api/v1/calculators/mass-concentration, strict Pydantic schemas, domain tests, and API integration tests.
- Integrated a separate Calculator 10 panel and equivalent-unit result display in the shared Next.js workspace; existing PPM/PPB behavior remains separate and unchanged.
- Added docs/MASS_CONCENTRATION_CALCULATOR_SPEC.md and a recoverable pre-change backup.
- Verification: 270 Python tests passed; frontend ESLint, TypeScript check, and optimized production build passed. Live HTTP smoke checks remain to be completed.


## 2026-12-10 — Calculator 11: Solution preparation
- Added an independent domain engine for preparation from a solid reagent and preparation by stock-solution dilution.
- Solid workflow calculates required amount and mass from target molarity, final volume, chemical formula, and molar mass.
- Stock workflow calculates required aliquot using C1V1 = C2V2 and reports an ideal volume-difference estimate with an explicit final-volume instruction.
- Added strict Pydantic request/response schemas and POST /api/v1/calculators/solution-preparation.
- Added unit and API integration tests; full Python suite now reports 297 passed.
- Integrated Calculator 11 into the shared Next.js workspace with separate solid and stock workflows.
- Added docs/SOLUTION_PREPARATION_CALCULATOR_SPEC.md and a recoverable pre-change backup at docs/backup-before-solution-preparation-20261210-171931/.
- Verification: frontend ESLint, TypeScript check, and optimized production build passed. Live checks verified NaCl mass preparation, stock dilution, HTTP 422 for an insufficient stock concentration, API health, and homepage HTTP 200.


## 2026-12-10 ? Chemistry calculator category navigation
- Reorganized the calculator workspace into three top-level categories: Solution Chemistry, Acid-Base Chemistry, and Stoichiometry.
- Grouped the nine existing solution calculators under Solution Chemistry.
- Added Acid-Base Chemistry as a reserved category for future calculator development.
- Moved Molecular Weight / Molar Mass and Mole Conversions into the Stoichiometry category.
- Kept all existing domain engines, API endpoints, calculation behavior, and scientific tests unchanged.
- Created a recoverable pre-change backup at docs/backup-before-calculator-categories-20261210-185032/.


## 2026-12-10 ? Acid-Base Chemistry: pH and pOH calculators
- Added concentration-based pH and pOH calculation engine with explicit M, mM, uM, and nM conversion.
- Added strict Pydantic schemas and separate FastAPI endpoints for pH and pOH.
- Added domain and API tests covering known-answer examples, unit conversions, invalid inputs, and scientific limitations.
- Integrated separate pH and pOH cards, forms, and result panels into the Acid-Base Chemistry category.
- Documented the concentration/activity distinction and temperature dependence of pKw; no universal pH + pOH = 14 assumption is made.
- Created a recoverable pre-change backup at docs/backup-before-ph-poh-calculators-20261210-190059/.


## 2026-12-10 ? Acid-Base Chemistry: ion concentration calculators
- Added frontend tools for estimating hydrogen-ion concentration from pH and hydroxide-ion concentration from pOH.
- Reused the independent domain functions, API schema, and FastAPI endpoints already present in the acid-base implementation.
- Results show mol/L, mmol/L, umol/L, and nmol/L, with calculation steps and activity-coefficient limitations.
- Added docs/ION_CONCENTRATION_CALCULATORS_SPEC.md and updated project architecture/testing/status documentation.
- Created pre-change backup at docs/backup-before-ion-concentration-calculators-20261210-191907/.
- Verification: 371 Python tests passed; frontend ESLint, TypeScript, and production build passed; live API examples and HTTP 422 validation passed.



## 2026-12-10 — Acid-base expansion
- Added strong acid/base calculations with explicit stoichiometric ion-equivalent input.
- Added monoprotic weak acid/base equilibrium calculations using an exact quadratic solution.
- Added API schemas/routes, frontend panels, calculation steps, and scientific limitations.
- Explicitly documented exclusions: polyprotic systems, buffers/buffer capacity, multiple-acid/base mixtures, and coupled acid-base equilibria.


## 2026-12-10 — Buffer preparation calculator
- Added acidic and basic conjugate-pair buffer composition calculations using Henderson-Hasselbalch.
- Added total buffer concentration, target pH, pKa and final volume inputs; outputs include component concentrations and mole amounts.
- Added optional theoretical mass calculation from user-supplied molar masses for both components.
- Added preparation instructions, API endpoint, frontend tool, scientific limitations and tests.

## 2026-12-12 — Limiting reagent and excess reagent calculators
- Added a shared stoichiometry engine that parses an already-balanced neutral chemical equation and verifies atom conservation before calculation.
- Added limiting-reagent identification from available moles divided by balanced coefficients, including co-limiting ties and theoretical product amounts.
- Added excess-reactant remaining amounts and masses after complete consumption of the limiting reagent.
- Supports reactant quantities in mol, mmol, g, and mg using the shared molecular-weight engine.
- Added separate FastAPI endpoints, Pydantic schemas, domain/API tests, and a specification document.
- Integrated both tools into Stoichiometry as calculators 03 and 04; the category now contains four tools.
- Verification: 429 Python tests passed; frontend ESLint, TypeScript, and optimized Next.js production build passed.
- Scientific guardrail: the equation must already be balanced; automatic equation balancing, ionic charges, side reactions, and actual experimental yield are outside scope.

## 2026-12-12 — Yield and chemical equation balancing
- Added theoretical yield for a selected product based on the limiting reagent and balanced stoichiometric coefficients.
- Added percentage yield from actual product amount or mass compared with theoretical yield. Results above 100% are retained and explained, not silently capped.
- Added chemical equation balancing using exact rational linear algebra, smallest positive integer coefficients, and per-element atom conservation verification.
- Added dedicated schemas, three API endpoints, unit/API tests, and a specification document.
- Integrated as Stoichiometry tools 05–07; Stoichiometry now contains seven tools.
- Verification: 453 Python tests passed; frontend ESLint, TypeScript check, and optimized Next.js production build passed.
- Limitations: neutral supported formulas only; reactant/product species must be supplied correctly; ionic/redox half-reactions and reaction prediction are unsupported.


## 2026-12-12 - Mass-to-mass stoichiometry
- Added a dedicated Reactant and Product Mass calculator using one known reactant mass and a validated balanced equation.
- Calculates required mass for each reactant and theoretical mass for each product, with molar masses, mole amounts, reaction extent, calculation steps, and scientific limitations.
- Added Pydantic schemas, `POST /api/v1/calculators/mass-to-mass`, unit and integration tests, and a scientific specification.
- Integrated as Stoichiometry tool 08; Stoichiometry now contains eight tools (24 calculators across all three categories).
- The calculator assumes other reactants are present in stoichiometric quantities and is explicitly distinguished from limiting-reagent analysis.
- Verification: 468 Python tests passed (one existing Starlette/httpx deprecation warning); frontend ESLint, TypeScript check, and optimized Next.js production build passed. Live HTTP smoke test and production bundle check passed.


## 2026-12-13 — Category 04: Titration
- Added seven titration domain calculations, strict Pydantic schemas, and API endpoints for acid-base titration, molarity determination, normality determination, equivalent weight, endpoint analysis, theoretical titration curves, and unknown concentration determination.
- Integrated Category 04 into the unified Next.js calculator workspace with seven selectable tools, tool-specific starter JSON requests, API submission, and structured results.
- Distinguishes theoretical equivalence point from observed endpoint; reaction n-factors/equivalence factors are explicit inputs.
- Titration curve model is limited to ideal aqueous 25 °C strong-acid/strong-base and monoprotic weak-acid/strong-base systems.
- Added docs/TITRATION_CATEGORY_SPEC.md and unit/API coverage.
- Verification: 490 Python tests passed (one existing Starlette/httpx deprecation warning); frontend ESLint, TypeScript check, and optimized production build passed.


## 2026-12-13 — Spectroscopy Studio and homepage workspaces
- Replaced the homepage with two primary workspace cards: Chemistry Calculators and Spectroscopy Studio.
- Moved the existing calculator workspace to /calculators without changing its domain engines or API endpoints; retained the established category and calculator sequence.
- Added Spectroscopy Studio route /spectroscopy for UV-Visible, FTIR, Raman, Fluorescence, and NMR workflows.
- Added CSV/TXT/XLSX upload, numeric column mapping, source-file preservation, preview metadata, preprocessing audit trail, tentative peak detection, FTIR reference hints, UV-Visible lambda-max and Beer–Lambert calibration, multi-file overlay, and SVG/PNG/CSV/browser-PDF export controls.
- Added FastAPI spectroscopy upload, analyze, compare, and Beer–Lambert endpoints.
- Added spectroscopy unit and API integration tests and docs/SPECTROSCOPY_STUDIO_SPEC.md.
- Known limits are documented: legacy XLS not enabled, no automatic transmittance conversion, simple endpoint baseline and moving-average smoothing, tentative peak detector, and no full instrument metadata interpretation.


## 2026-12-13 — Interactive Gaussian cube visualization
- Added 3Dmol.js (BSD-3-Clause) as the browser molecular/volumetric visualization engine.
- Upgraded Computational Chemistry Studio cube workflow from metadata-only inspection to direct volumetric cube rendering.
- Added signed positive/negative isosurfaces, adjustable isovalue, 3D atom/bond overlay, rotate/zoom/pan interaction, camera reset and PNG export.
- Viewer validates that the cube scalar grid is complete, finite and nonconstant before attempting surface generation. Cube identity/provenance (HOMO, LUMO, density, ESP, etc.) is not inferred; it must be confirmed from the generating Gaussian workflow.
- Frontend ESLint, TypeScript check and optimized Next.js production build passed.
- Live visual verification against the user's specific MOL_29cube.cube remains to be performed when that file is available in the active desktop workspace.


## 2026-12-13 — Interactive Chemistry Learning (Workspace 05)
- Added /learning with five learning sections: Atomic Structure, Chemical Bonding, Physical Chemistry, Organic Chemistry, and Practice & Notes.
- Added 118-element periodic-table selector, electron-configuration teaching display, atomic composition explorer, and quantum-number reference.
- Added ionic/covalent/coordinate bonding examples, hybridization reference and VSEPR shape selector.
- Added first-order kinetics curve and calculator, Q-versus-K equilibrium lesson, RT/1/T thermodynamics panel, illustrative Zn/Cu cell, and ideal strong/strong titration control.
- Added functional-group text-pattern hints, S_N2 storyboard, isomerism introduction, quiz with feedback, and downloadable notes.
- Added Workspace 05 card to homepage and updated site metadata.
- Added docs/INTERACTIVE_CHEMISTRY_LEARNING_SPEC.md documenting scope and scientific limitations.
- Frontend TypeScript, ESLint and optimized Next.js production build passed; /learning is statically prerendered.
- Limitations: no wavefunction renderer, no numerical equilibrium solver, no weak-acid titration solver, no experimental electrochemical cell model; functional-group detection is text-pattern only; VSEPR/mechanism visuals are schematic.
