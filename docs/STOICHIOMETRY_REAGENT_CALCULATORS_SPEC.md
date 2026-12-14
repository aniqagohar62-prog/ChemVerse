# Limiting Reagent and Excess Reagent Calculators

## Scope
Two independent Stoichiometry tools share one validated calculation engine:
- Limiting Reagent identifies the reactant with the smallest available-moles / balanced-coefficient ratio and reports theoretical product amounts.
- Excess Reagent reports the amount and mass of each reactant remaining after complete consumption of the limiting reagent.

## Inputs
- A correctly balanced neutral chemical equation using `->`, `→`, or `=`.
- Exactly one quantity for every reactant, matched by formula.
- Reactant quantities in mol, mmol, g, or mg.
- Two to ten reactant species and up to ten product species per side.

## Scientific method
1. Parse the equation into reactant and product species and integer coefficients.
2. Parse each formula using the shared ChemVerse molecular-weight formula parser.
3. Verify exact atom conservation for every element; equation balancing is not performed.
4. Convert each entered reactant amount to moles.
5. Calculate (n_i / \nu_i) for each reactant; the smallest value is the reaction extent and identifies the limiting reagent. Ties within relative tolerance (10^{-12}) are reported as co-limiting.
6. Calculate consumed and remaining reactant amounts and theoretical product amounts using the balanced coefficients.
7. Convert remaining excess and theoretical product amounts to masses using the shared molecular-weight engine.

## Assumptions and limitations
- Neutral formulas only; ionic charges, redox half-reactions, phase effects, and coupled reaction networks are unsupported.
- The equation must already be balanced.
- Exactly one amount is required for each reactant; product amounts are not inputs.
- Assumes complete consumption of the limiting reagent and no side reactions, incomplete conversion, or material loss.
- Theoretical product is not actual experimental yield.
- Atomic weights inherit the shared RDKit representative atomic-weight source and limitations.

## Reference examples
For (2H_2 + O_2 \rightarrow 2H_2O), with 4 mol H2 and 1 mol O2:
- (4/2 = 2) mol reaction extent from H2.
- (1/1 = 1) mol reaction extent from O2.
- O2 is limiting; 2 mol H2O can form.
- 2 mol H2 remains in excess, corresponding to approximately 4.032 g using the current molar-mass table.
