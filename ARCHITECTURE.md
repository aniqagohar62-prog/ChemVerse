# ChemVerse Architecture

## Approved architecture decisions
| Area | Decision |
|---|---|
| Frontend | Next.js + React + TypeScript |
| Backend | FastAPI + Python |
| Architecture style | Modular monolith |
| Delivery priority | Complete Release 1 first |
| Scientific logic | Independent of UI and API transport |
| Calculator implementation | Twenty-three chemistry calculator tools grouped in three frontend categories (Solution Chemistry, Acid-Base Chemistry, Stoichiometry); scientific/UX acceptance reviews pending |

## Architectural principles
1. The frontend communicates with the backend through documented HTTP API contracts.
2. Scientific calculations live in reusable Python domain functions, not in route handlers or UI components.
3. Each product module owns its schemas, validation, services, and tests while reusing common chemistry utilities.
4. API routes validate requests, call domain services, and return structured results; they must not duplicate formulas.
5. Experimental, simulated, calculated, and predicted results must be labeled distinctly.
6. Uploaded files are untrusted data. Never execute uploaded scripts or arbitrary code.
7. Start as a modular monolith. Do not introduce microservices, a message broker, or a database until a demonstrated requirement justifies them.

## Current project layout (preserved)
- src/frontend/ — Next.js + React + TypeScript application; calculator workspace groups nine solution calculators under Solution Chemistry, seven tools under Acid-Base Chemistry, and molecular weight, mole conversions, limiting reagent, excess reagent, theoretical yield, percentage yield, and equation balancing under Stoichiometry. /calculators/mole redirects to the shared workspace.
- src/backend/api/ — FastAPI application, routes, and Pydantic API schemas; independent endpoints cover solution chemistry, acid-base chemistry, buffer preparation, molecular-weight and mole conversion, limiting/excess reagents, theoretical/percentage yield, and equation balancing.
- src/backend/core/ — configuration, application setup, and shared infrastructure.
- src/backend/services/ — orchestration and application services.
- src/backend/chemistry/ — chemistry domain logic, units, constants, and validation.
- src/modules/ — product modules.
- src/modules/chemistry_calculators/ — Release 1 calculator domain logic; includes molecular-weight, mole-conversion, concentration, acid-base, buffer-preparation, limiting/excess-reagent, theoretical/percentage-yield, and exact-rational equation-balancing engines.
- src/modules/nlo_gjf_generator/ — reserved integration location; currently a placeholder.
- tests/unit/ — isolated scientific and application unit tests.
- tests/integration/ — API and cross-module tests.
- data/, assets/, config/, scripts/, logs/, and docs/ — supporting resources.

This is the verified current directory layout. Twenty-four calculator tools are exposed across three categories. Solution Chemistry exposes nine calculators; Acid-Base Chemistry exposes seven tools; Stoichiometry exposes eight tools: molecular weight, mole conversions, limiting reagent, excess reagent, theoretical yield, percentage yield, chemical equation balancing, and mass-to-mass stoichiometry. The two reagent calculators use a shared, independently testable stoichiometry engine and separate API endpoints. The former mole URL is retained as a redirect alias. Python tests and frontend lint/type/build checks pass; scientific data review, browser interaction, accessibility, and responsive UX validation remain release gates.

## Planned application boundaries
### Frontend
The Next.js application will provide the public website, navigation, tool directory, calculator forms, result explanations, data visualizations, and download interactions. React components should be reusable and typed. Plotly.js is the planned charting library.

### Backend
FastAPI will expose a versioned API (planned prefix: /api/v1). Python modules will contain the scientific logic. Pydantic request/response schemas will define API contracts and validation boundaries.

### Scientific and data libraries
Planned libraries include NumPy, SciPy, pandas, Matplotlib/Plotly, RDKit, scikit-learn, SHAP, and cclib where required. Dependencies will be introduced module-by-module rather than installed all at once.

### Persistence and background work
A database, user accounts, persistent project storage, and background job queue are deferred. Release 1 should keep basic tools usable without registration. File handling should use controlled temporary storage with explicit size/type limits and cleanup.

## Existing NLO-GJF integration boundary
The existing Streamlit application at C:\Desktop\NLO-GJF-GENERATOR remains separate and unchanged. A later integration should extract reusable scientific logic, separate pure GJF-content generation from filesystem writes, expose validated API operations, and compare output parity against the original application. Do not migrate or replace the Streamlit app until parity is demonstrated.

## Deferred decisions
- Exact dependency versions and lockfiles.
- Database and authentication provider.
- Cloud hosting, deployment topology, and production storage.
- Background task infrastructure.
- Production upload quotas and retention policy.

These decisions will be made when the relevant release requirements are defined.


## Calculator 06 — Normality
- Domain engine: `src/modules/chemistry_calculators/normality_calculator.py`.
- API: `POST /api/v1/calculators/normality`.
- Frontend: integrated in the shared calculator workspace.
- The user supplies n-factor manually; the app does not infer reaction stoichiometry or equivalence context.

## Calculator 07 — Percentage concentration
- Domain engine: `src/modules/chemistry_calculators/percentage_concentration.py`.
- API: `POST /api/v1/calculators/percentage-concentration`.
- Frontend: integrated as Calculator 07 in the shared workspace.
- Supports % w/w, % w/v, and % v/v; uses total solution mass or final total solution volume as appropriate.

## Calculator 08 — Mole fraction
- Domain engine: `src/modules/chemistry_calculators/mole_fraction.py`.
- API: `POST /api/v1/calculators/mole-fraction`.
- Frontend: integrated as Calculator 08; current UI supports up to ten named components.
- Inputs are amounts of substance in mol, mmol, or umol; no mass-to-moles inference is performed.

## Calculator 09 — PPM and PPB
- Domain engine: `src/modules/chemistry_calculators/ppm_ppb_calculator.py`.
- API: `POST /api/v1/calculators/ppm-ppb`.
- Frontend: integrated as Calculator 09 in the shared workspace.
- Mass fraction reports ppm and ppb; mass/volume reports mg/L and ug/L without assuming density.

## Calculator 09 — PPM and PPB
- Domain engine: `src/modules/chemistry_calculators/ppm_ppb_calculator.py`.
- API: `POST /api/v1/calculators/ppm-ppb`.
- Frontend: integrated as Calculator 09 in the shared workspace.
- Mass fraction reports ppm and ppb; mass/volume reports mg/L and ug/L without assuming density.


## Calculator 10 — Mass concentration
- Domain engine: `src/modules/chemistry_calculators/mass_concentration.py`.
- API: `POST /api/v1/calculators/mass-concentration`.
- Frontend: integrated as Calculator 10 in the shared workspace.
- Reports explicit mass-per-volume units without inferring density, molarity, ppm, or ppb.

## Calculator 11 — Solution preparation
- Domain engine: `src/modules/chemistry_calculators/solution_preparation.py`.
- API: `POST /api/v1/calculators/solution-preparation`.
- Frontend: integrated as Calculator 11 with solid-solute and stock-dilution workflows.
- Solid workflow calculates required solute mass from target molarity, final volume, formula, and molar mass; stock workflow calculates aliquot volume using C1V1 = C2V2.
- Preparation guidance requires making up to final total volume and clearly identifies the ideal nature of the volume-difference estimate.


## Chemistry calculator category navigation
- **Solution Chemistry:** molarity, molality, normality, dilution, percentage concentration, mole fraction, PPM/PPB, mass concentration, and solution preparation.
- **Acid-Base Chemistry:** pH and pOH calculators.
- **Stoichiometry:** molecular weight / molar mass, mole conversions, limiting reagent, and excess reagent.
- Category selection is a frontend navigation concern only. It does not change backend route contracts, domain engines, calculation formulas, or test coverage.


## Acid-Base calculator architecture
- Domain engine: src/modules/chemistry_calculators/acid_base_calculator.py.
- API endpoints: POST /api/v1/calculators/ph and POST /api/v1/calculators/poh.
- Both endpoints accept positive finite concentration in M, mM, uM, or nM; the pH route interprets it as [H+], and the pOH route as [OH-].
- The frontend exposes pH and pOH as separate tools within the Acid-Base Chemistry category.
- Concentration/activity distinction and temperature-dependent pKw are explicitly documented; pH + pOH = 14 is not assumed.


## Inverse Acid-Base concentration calculators
- Domain functions: calculate_hydrogen_ion_concentration and calculate_hydroxide_ion_concentration in src/modules/chemistry_calculators/acid_base_calculator.py.
- API endpoints: POST /api/v1/calculators/hydrogen-ion-concentration and POST /api/v1/calculators/hydroxide-ion-concentration.
- Inputs: finite pH or pOH values; outputs: mol/L, mmol/L, umol/L, and nmol/L.
- The calculation estimates concentration from activity by assuming activity coefficient approximately 1. It does not derive pH from pOH or assume pKw = 14.
- Frontend: two additional independent tools in the Acid-Base Chemistry category.


## Mass-to-mass stoichiometry
- Domain engine: `src/modules/chemistry_calculators/stoichiometry_mass.py`.
- API schema: `src/backend/api/schemas/stoichiometry_mass.py`.
- API endpoint: `POST /api/v1/calculators/mass-to-mass`.
- Input: balanced neutral equation, one reactant formula, known reactant mass in mg/g/kg.
- Output: calculated stoichiometric masses and mole amounts for every reactant and product, reaction extent, calculation steps, and limitations.
- Uses the shared equation parser for atom-balance validation and molecular-weight engine for formula masses. Assumes all other reactants are available stoichiometrically; this is not a limiting-reagent calculation.
- Frontend: Stoichiometry calculator card 08.


The mass-to-mass stoichiometry tool calculates stoichiometrically required reactant and theoretical product masses from one known reactant mass; it assumes all other reactants are present in the required ratios.


## Titration category
- Domain engine: src/modules/chemistry_calculators/titration_calculators.py.
- Request/response schemas: src/backend/api/schemas/titration_calculators.py.
- Seven POST endpoints are registered below /api/v1/calculators/titration/: acid-base, molarity, normality, equivalent-weight, endpoint-analysis, curve, and unknown-concentration.
- The category is integrated in the shared Next.js calculator workspace. It dispatches by selected calculator ID and displays the API result, calculation steps, and notes.
- Curve calculations support ideal aqueous strong-acid/strong-base and monoprotic weak-acid/strong-base models at 25 °C only. Equivalence factors and n-factors remain user inputs; endpoint volume is not treated as identical to equivalence volume.


## Spectroscopy Studio architecture (2026-12-13)
- Frontend routes: / is the two-workspace homepage; /calculators contains the unchanged calculator workspace; /spectroscopy contains the spectroscopy UI.
- Domain/service logic: src/modules/spectroscopy/processing.py handles upload validation/storage, tabular parsing, numeric column mapping, preprocessing, tentative peak suggestions, FTIR range hints, and Beer–Lambert regression.
- API: src/backend/api/routes/spectroscopy.py mounted under /api/v1/spectroscopy.
- Source uploads are preserved in data/input/spectroscopy with generated opaque file IDs. Processed values are derived in memory and returned separately; source files are not overwritten.
- Current architecture remains a modular monolith (Next.js frontend + FastAPI/Python backend). No new database or background worker was introduced.
