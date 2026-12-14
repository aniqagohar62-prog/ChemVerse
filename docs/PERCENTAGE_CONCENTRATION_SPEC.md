# Percentage Concentration Calculator Specification

## Purpose
Calculate percentage concentration using three common and distinct definitions.

## Supported definitions
- Mass by mass (% w/w): (mass of solute / total mass of solution) × 100. Result is g solute per 100 g solution.
- Mass by volume (% w/v): (mass of solute in g / final solution volume in mL) × 100. Result is g solute per 100 mL solution.
- Volume by volume (% v/v): (volume of solute / final total solution volume) × 100. Result is mL solute per 100 mL solution.

## Inputs and units
- % w/w: solute mass and total solution mass, each in mg, g, or kg.
- % w/v: solute mass in mg, g, or kg; final total solution volume in mL or L.
- % v/v: solute volume in uL, mL, or L; final total solution volume in mL or L.

## Validation and assumptions
- Inputs must be positive, finite numeric quantities; booleans and incompatible units are rejected.
- For % w/w and % v/v, the solute amount cannot exceed the stated total solution mass or volume.
- % w/v is not constrained to 100%; it is a mass-per-volume ratio, not a mass fraction.
- Use total solution mass or final total solution volume, not solvent mass or solvent volume.
- The tool does not infer density or convert between mass and volume.
- % v/v uses reported component and final volumes; volume contraction/expansion is not modelled.
- No significant-figure rounding policy is applied.

## Validation examples
1. 10 g solute in 100 g solution -> 10% w/w.
2. 5 g solute in 100 mL solution -> 5% w/v.
3. 10 mL solute in 100 mL solution -> 10% v/v.
4. 50 mg solute in 1 g solution -> 5% w/w.

## API
POST /api/v1/calculators/percentage-concentration
