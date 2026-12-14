# PPM and PPB Calculator Specification

## Purpose
Calculate trace concentration on an explicit basis without treating mass fraction and mass/volume concentration as interchangeable.

## Supported bases

### 1. Mass fraction (mass/mass)
The solute mass is divided by the total sample mass.
- ppm = mass fraction × 10^6 = mg/kg.
- ppb = mass fraction × 10^9 = µg/kg.
- Solute mass units: ng, µg, mg, g.
- Total sample mass units: mg, g, kg.
- Solute mass cannot exceed total sample mass.

### 2. Mass concentration (mass/volume)
The solute mass is divided by the final total sample volume.
- Reports mg/L and µg/L.
- Solute mass units: ng, µg, mg, g.
- Final sample volume units: mL, L.
- Does not label mg/L or µg/L as ppm or ppb automatically.

## Density and equivalence
ppm and ppb are dimensionless ratios. For mass fraction, 1 ppm = 1 mg/kg and 1 ppb = 1 µg/kg. A mass/volume concentration such as mg/L cannot be converted to mass-fraction ppm without the sample density. No density of 1 kg/L or dilute-water approximation is assumed.

## Validation
- All quantities must be numeric, positive, and finite.
- Units must match the selected basis.
- Reject unsupported units and extra API fields.
- Reject solute mass greater than total sample mass on mass-fraction basis.
- Numeric overflow/underflow is checked after unit normalization and calculation.

## Assumptions and limitations
- The mass-fraction denominator is total sample mass, not solvent mass unless the entire sample is the solvent.
- The mass/volume denominator is final total sample volume.
- All inputs must refer to the same sample.
- No significant-figure rounding policy is applied.
- No density inference, solution speciation, or non-ideal behavior is modeled.

## Validation examples
1. 1 mg solute in 1 kg sample = 1 ppm = 1000 ppb.
2. 1 µg solute in 1 kg sample = 0.001 ppm = 1 ppb.
3. 0.5 g solute in 2 kg sample = 250 ppm = 250000 ppb.
4. 5 mg solute in 2 L sample = 2.5 mg/L = 2500 µg/L; ppm/ppb are not inferred without density.

## API
POST /api/v1/calculators/ppm-ppb
