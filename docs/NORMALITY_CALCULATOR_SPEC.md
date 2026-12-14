# Normality Calculator Specification

## Purpose
Calculate normality from a known amount or mass of solute, the final solution volume, and a manually supplied reaction n-factor.

## Scientific definition
Normality is equivalents of reactive species per litre of solution:
N = equivalents / V = (n × n-factor) / V = M × n-factor.
The n-factor is context-dependent: it must be defined for the particular balanced reaction and equivalence convention. It cannot be reliably inferred from a molecular formula alone.

## Inputs
- Basis: amount of substance or solute mass.
- Amount: umol, mmol, mol; or mass: mg, g, kg plus chemical formula.
- Manually entered positive finite n-factor (equivalents per mole).
- Final total solution volume: mL or L.

## Outputs
- Normality in eq/L (N) and meq/L.
- Molarity in mol/L for transparency.
- Amount in mol, supplied n-factor, calculation steps, provenance and limitations.
- Molar mass when mass-based input is used.

## Assumptions and limitations
- The user is responsible for supplying the correct n-factor for the specific reaction.
- The calculator does not balance reactions, infer n-factor, determine endpoint chemistry, or decide the equivalence convention.
- Final solution volume is used, not solvent volume.
- Mass-based results inherit the molecular-weight engine's representative RDKit atomic-weight limitations.
- No significant-figure rounding policy is applied.

## Validation examples
1. 0.1 mol solute, n-factor 2, final volume 1 L -> 0.2 eq/L (0.2 N), 0.1 mol/L.
2. 100 mmol solute, n-factor 0.5, final volume 500 mL -> 0.1 eq/L (0.1 N), 0.2 mol/L.
3. 4.9 g H2SO4, n-factor 2, final volume 1 L -> approximately 0.1 N using the current molecular-weight engine (test tolerance accounts for representative atomic weights).

## API
POST /api/v1/calculators/normality
