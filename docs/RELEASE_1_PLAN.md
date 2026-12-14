# ChemVerse Release 1 — Essentials Plan

## Goal
Deliver a useful, reliable public chemistry website with a responsive interface, chemistry calculators, introductory laboratory-data analysis, and foundational spectroscopy plotting. Release 1 is the first complete product release; later modules must not delay its completion.

## Included scope
1. Public website shell: Home, tool directory, search/filter, category navigation, About, responsive layout, and accessible shared components.
2. Shared calculation experience: typed inputs, unit selection, validation, displayed formula, transparent calculation steps, result and units, assumptions/limitations, and export where appropriate.
3. Solution chemistry calculators.
4. Core acid-base calculators.
5. Stoichiometry and basic titration tools.
6. Introductory physical chemistry calculators.
7. Basic reaction-kinetics analysis from user-provided time/concentration data.
8. UV-Vis and FTIR/IR data plotting and basic peak assistance.
9. CSV and PDF export for supported results and reports.

## Deferred scope
- NLO-GJF integration and Gaussian output parsing (planned Release 3).
- Molecular Studio and 3D molecular editing (planned Release 2).
- Advanced virtual-lab digitization/OCR and simulated experiments.
- NMR, Raman, fluorescence, and advanced spectroscopy workflows.
- Interactive learning/quiz system.
- AI/ML model training, prediction, and SHAP explainability.
- User accounts, cloud project storage, and collaboration.
- Public execution of Gaussian jobs.

## Proposed delivery sequence

### Phase 0 — Engineering foundation (planning/setup only)
- Create the approved Next.js and FastAPI application scaffolding after setup approval.
- Establish development environments, dependency manifests, formatting/linting, test framework, API conventions, and configuration handling.
- Add a health endpoint and frontend-to-backend connectivity test.
- No calculator implementation is included in this phase.

### Phase 1 — Shared platform experience
- Homepage, navigation, tool directory, category pages, search/filter.
- Reusable form, input, unit selector, result, explanation, error, and export components.
- Shared backend validation, unit conversion utilities, and API error model.
- Accessibility and responsive layout checks.

### Phase 2 — Solution chemistry
Recommended initial tools:
1. Molecular weight calculator.
2. Mole calculator.
3. Molarity calculator.
4. Dilution calculator.
5. Molality calculator.
6. Solution preparation calculator.

Additional solution calculations can follow once supported concentration conventions and unit rules are documented.

### Phase 3 — Acid-base, stoichiometry, and titration
6. Strong acid/base pH calculator.
7. Limiting reagent calculator.
8. Theoretical yield and percentage yield calculator.
9. Basic acid-base titration calculator.

Buffer, weak acid/base equilibrium, titration curves, equation balancing, and other advanced cases require explicit scientific scope and validation examples before inclusion.

### Phase 4 — Data analysis and spectroscopy
10. UV-Vis spectrum plotter with CSV/TXT upload, wavelength/absorbance selection, basic peak detection, and export.
11. Basic kinetics data analysis: concentration vs time, zero-/first-/second-order linearized views, regression statistics, residuals, half-life where model assumptions permit, and comparison of candidate models.
12. FTIR/IR spectrum plotting and basic peak assistance.

For kinetics, reaction order must not be selected solely by the largest R-squared value. Show fit diagnostics and limitations. Peak detection is assistance, not definitive chemical identification.

## Shared acceptance criteria for every calculator
- Inputs and output units are explicit.
- Formula and calculation method are visible.
- Calculation steps are reproducible from displayed inputs.
- Unit conversions are dimensionally correct and tested.
- Missing, malformed, non-finite, and out-of-range inputs are handled safely.
- Precision and significant-figure behavior are documented.
- Assumptions, idealizations, and limitations are stated.
- At least one independently verified known-answer example is included.
- Unit, boundary, invalid-input, and API tests pass.
- Results can be exported where the tool requirements call for it.

## Shared acceptance criteria for data/spectroscopy tools
- Preserve the original uploaded file; processing creates a separate representation.
- Preview data and let the user select or confirm columns and units.
- Reject unsupported, empty, malformed, or oversized files with clear errors.
- Document every processing operation such as baseline correction or smoothing.
- Never silently invent missing values or infer experimental conditions.
- Label automated peak suggestions as tentative.
- Exports include units, selected processing steps, and relevant metadata.

## Scientific validation register
Before implementation, create a reference record for each calculation family. Each record should state the authoritative source or independently checked reference example, input values, expected result, units, tolerance, assumptions, and date checked. No formula or reference value is approved merely because it is common in software examples.

## Release 1 completion gate
- All included tools meet their acceptance criteria.
- Scientific validation records are complete.
- Unit, API, frontend, and integration tests pass.
- Invalid-input and upload behavior is tested.
- User-facing documentation and limitations are available.
- No unresolved critical scientific or security issues remain.

## Approval boundary
The user approved the first Release 1 calculator on 2026-12-10, then authorized the mole, molarity, dilution, and molality calculators. Molecular-weight, mole, molarity, molality, and dilution calculators now have separate domain engines and FastAPI endpoints and are presented in one selectable Next.js workspace. Mole and mass-based molarity/molality calculations reuse the molecular-weight engine. Scientific and UX acceptance reviews remain outstanding; software test success does not constitute final scientific release approval.


## User-approved Spectroscopy Studio priority update (2026-12-13)
The user selected Spectroscopy Studio as the next priority instead of chemical kinetics. The homepage now presents two primary workspaces: Chemistry Calculators and Spectroscopy Studio. The spectroscopy scope includes UV-Visible, FTIR, Raman, Fluorescence, and NMR. Chemical kinetics is deferred until the user explicitly prioritizes it. See docs/SPECTROSCOPY_STUDIO_SPEC.md for the current implementation and limits.
