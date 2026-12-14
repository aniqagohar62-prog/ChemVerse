# Mass Concentration Calculator Specification

## Purpose
Calculate the mass of a solute per final total solution volume and report equivalent mass-per-volume units. This is a separate tool from the PPM/PPB calculator: it does not calculate mass fraction, ppm, or ppb.

## Definition
\[
\rho_m = \frac{m_{\text{solute}}}{V_{\text{final solution}}}
\]
The term used in this tool is mass concentration, with dimensions of mass per volume. The canonical internal/result unit is g/L.

## Inputs
- Solute mass units: ng, µg, mg, g, kg.
- Final total solution volume units: µL, mL, L.
- Both inputs must be numeric, positive, and finite.
- The denominator is final total solution volume, not the initial solvent volume.

## Reported equivalent units
- g/L
- mg/L
- µg/L
- kg/m³
- mg/mL
- µg/mL
- g/mL

Conversions are generated from the same canonical g/L value:
- 1 g/L = 1000 mg/L = 1,000,000 µg/L.
- 1 g/L = 1 kg/m³ = 1 mg/mL = 1000 µg/mL = 0.001 g/mL.

## Validation
- Reject zero, negative, boolean, nonnumeric, NaN, and infinite inputs.
- Reject unsupported mass or volume units.
- Check normalized mass and volume for numeric underflow/overflow.
- Check every reported equivalent concentration for finite, positive representability.
- API rejects unexpected fields.

## Scientific distinctions and limitations
- Mass concentration (mass/volume) is not molarity (amount/volume).
- Mass concentration is not a dimensionless mass fraction.
- Do not label mg/L or µg/L as ppm/ppb without density and the required basis conversion.
- No density, solution nonideality, chemical reaction, or solute speciation is inferred.
- No significant-figure rounding policy is applied.

## Validation examples
1. 1 g solute in 1 L final solution = 1 g/L = 1000 mg/L = 1,000,000 µg/L = 1 kg/m³ = 1 mg/mL = 1000 µg/mL = 0.001 g/mL.
2. 5 mg solute in 2 mL final solution = 2.5 mg/mL = 2.5 g/L.
3. 5 µg solute in 2 L final solution = 2.5 µg/L = 0.0025 mg/L.
4. 10 ng solute in 2 µL final solution = 5 mg/L.

## API
POST /api/v1/calculators/mass-concentration
