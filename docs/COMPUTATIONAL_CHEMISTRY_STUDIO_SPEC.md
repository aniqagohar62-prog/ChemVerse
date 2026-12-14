# Computational Chemistry Studio — Workspace 04

## Integration strategy
The original Streamlit NLO-GJF Generator at C:\Desktop\NLO-GJF-GENERATOR is retained unchanged and linked from the new workspace. Reusable domain logic was copied into src/modules/nlo_gjf_generator and adapted to separate input generation from fixed output-directory writes.

## Integrated capabilities
- RDKit SMILES validation, explicit hydrogens, ETKDGv3 conformer generation and MMFF94/UFF force-field optimization.
- Gaussian input templates for geometry optimization, single-point, frequency, TDDFT and existing static/dynamic NLO objectives.
- Functional, basis set, charge, multiplicity, memory, processor, frequency and optional route keyword validation.
- Single .gjf download; CSV/XLSX batch processing (maximum 250 rows), row-level failures and ZIP download.
- Gaussian .log/.out parsing and ZIP batches (maximum 50 files).
- SCF energy, dipole vector/magnitude, charge/multiplicity, recognized HOMO/LUMO energies, Gaussian TDDFT transition lines and optimized geometry when cclib recognizes it.
- Last Gaussian termination event determines completion status. Missing properties remain null. Directly parsed properties include source-line references.
- Calculated TDDFT transitions are not described as experimental lambda-max.
- Cube-file header, grid, origin and atom metadata inspection.
- Browser-based volumetric visualization with 3Dmol.js: signed positive/negative isosurfaces, adjustable contour magnitude, atom/bond overlay, camera reset and PNG export. The uploaded cube scalar field is rendered directly; ChemVerse does not infer whether it represents HOMO, LUMO, density or ESP.

## Remaining scientific work
1. Gaussian NLO output conventions vary by route and version. NLO response evidence lines are preserved, but alpha/beta/gamma tensor/scalar values are not promoted until representative user logs verify section formats, static/dynamic frequency and units. No guessed NLO values are returned.
2. Dashboard plots for HOMO/LUMO, energy, dipole, alpha/beta/gamma and absorption spectra remain pending.
3. Cube-file volumetric isosurface rendering is integrated using 3Dmol.js. The viewer validates a complete finite scalar grid, renders positive and negative contours, and overlays atom/bond coordinates. Users must identify cube provenance (HOMO, LUMO, density, ESP, etc.) from the Gaussian generation workflow. Parsed optimized-geometry visualization remains pending.
4. Route templates are adapted from the existing Streamlit application and still require scientific verification against the chosen Gaussian version and intended calculation.
5. Regression testing with representative normal, incomplete, TDDFT, static/dynamic NLO and checkpoint-derived files is required.

## API
GET /api/v1/computational/settings
POST /api/v1/computational/generate
POST /api/v1/computational/batch
POST /api/v1/computational/logs/parse
POST /api/v1/computational/logs/batch
POST /api/v1/computational/cube/inspect

Gaussian software is required to execute generated input files. ChemVerse does not execute Gaussian.
