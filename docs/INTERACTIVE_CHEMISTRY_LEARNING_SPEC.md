# Interactive Chemistry Learning Workspace

Route: /learning
Frontend: src/frontend/src/app/learning/page.tsx

## Delivered learning areas
- Clickable periodic-table element selector for 118 elements, with atomic number, group, period and an Aufbau-style electron-configuration display. Chromium and copper exceptions are included; heavy-element configurations are explicitly described as simplified.
- Atomic composition explorer for proton, neutron and electron counts, showing element identity, mass number and net charge.
- Quantum-number reference panel for n, l, m_l and m_s.
- Bonding concept selector for ionic, covalent and coordinate covalent examples; hybridization reference.
- VSEPR selector for common AXnEm configurations with schematic 2D atom arrangements and shape/angle descriptions.
- First-order kinetics simulator with adjustable k, initial concentration and elapsed time, a concentration-time graph, current concentration and half-life.
- Chemical equilibrium Q versus K concept panel.
- Thermodynamics temperature control showing RT and reciprocal temperature.
- Zn/Cu galvanic-cell conceptual panel with an explicitly illustrative load/voltage relation.
- Ideal strong-acid/strong-base titration demonstration for 10.0 mL of 0.100 M base and 0.100 M strong acid at 25 °C.
- Organic functional-group text-pattern hints, S_N2 storyboard, isomerism notes and link to RDKit Molecular Studio.
- Four conceptual quiz questions with feedback and downloadable plain-text learning notes.

## Scientific limitations
- The periodic-table electron configuration algorithm is a teaching approximation; it is not an authoritative source for every ground-state configuration, especially heavy elements and transition-metal exceptions.
- The orbital panel explains quantum numbers and orbital families but does not render quantum wavefunctions.
- VSEPR and mechanism views are schematic 2D diagrams, not molecular dynamics or 3D simulation.
- The functional-group panel uses simple text matching, not SMILES parsing or chemical substructure matching. Use Molecular Studio/RDKit for actual molecular parsing.
- Equilibrium is a qualitative Q/K lesson, not a numerical equilibrium-composition solver.
- Thermodynamics panel shows RT and 1/T only; it does not predict a reaction's thermodynamic properties.
- Electrochemical voltage/load response is illustrative, not experimental cell data.
- Titration is an ideal strong-acid/strong-base stoichiometric approximation. Weak-acid/base titrations and full activity corrections are not implemented here.
- Learning content is introductory and should not be treated as validated research software or a substitute for course-specific references.

No backend API or database was introduced. Existing workspaces and scientific engines remain unchanged.
