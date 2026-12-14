# Molecular Studio — Technical Specification

## Purpose
Molecular Studio is a local RDKit-backed molecular informatics workspace for converting molecular representations, calculating graph-based descriptors, visualizing structures and inspecting geometry from generated or uploaded coordinates.

## Molecular inputs
- SMILES strings are parsed and sanitized with RDKit.
- Structure uploads accept SDF, MOL and MOL2, up to 20 MiB.
- Multi-record SDF is supported; the first valid molecule is displayed and the number of valid records is reported.
- MOL2 support uses RDKit's MolFromMol2Block parser; unsupported atom types or malformed records can fail with a validation message.
- Legacy PDB, XYZ, CIF and proprietary instrument formats are not currently enabled.

## Structure generation and identity
- RDKit generates a 2D depiction in SVG format.
- RDKit generates an initial 3D conformer with ETKDGv3; explicit hydrogens are added to the 3D model.
- Reports molecular formula, canonical SMILES, isomeric SMILES and atom counts.
- SDF and MOL downloads contain the generated 3D coordinates.
- The browser viewer supports drag rotation, wheel/button zoom, reset view, atom labels, ball-and-stick, stick and space-filling display styles.

## Molecular descriptors
Core descriptors include molecular weight, exact molecular weight, Crippen LogP, TPSA, H-bond donors/acceptors, rotatable bonds, heavy atoms, ring counts, fraction Csp3, molar refractivity, QED, Bertz complexity, Balaban J, selected Kier-Hall indices and related topological values.
The complete RDKit descriptor registry is also returned, including numeric descriptors available in the installed RDKit version. Descriptor values depend on the molecular graph, charge, tautomeric state, stereochemistry and implicit/explicit hydrogen handling.

## Molecular geometry
- Bond lengths are measured from the generated or uploaded conformer coordinates.
- Bond angles are measured for pairs of neighbors around each atom.
- Dihedral angles are measured for connected four-atom paths.
- Output units are Å for bond lengths and degrees for angles/dihedrals.
- Geometry tables are capped at 250 entries per category to keep responses manageable.

## Scientific limitations
- ETKDG coordinates are initial computational conformer coordinates. This workspace does not currently run MMFF/UFF minimization or quantum-chemical geometry optimization.
- A generated conformer is not necessarily a global minimum, optimized structure or experimentally validated geometry.
- Geometry values from an uploaded MOL/SDF/MOL2 file reflect the coordinates stored in that file.
- Descriptor calculations are cheminformatics estimates and are not experimental measurements.
- For charged, tautomeric, salt, organometallic or stereochemically complex structures, confirm RDKit sanitization and the intended chemical representation before using results in research.
