# Reactant and Product Mass (Mass-to-Mass Stoichiometry) Calculator

## Scope
A dedicated Stoichiometry calculator uses the known mass of one reactant to calculate the stoichiometrically required masses of every reactant and the theoretical masses of every product in a balanced chemical equation.

## Inputs
- An already-balanced neutral chemical equation using `->`, `→`, or `=`.
- The formula of one reactant appearing on the left side of the equation.
- The known mass of that reactant in mg, g, or kg.

## Scientific method
1. Parse the balanced equation and verify exact atom conservation using the shared equation parser.
2. Match the selected basis reactant to exactly one reactant species.
3. Convert its mass to grams and calculate its molar amount using the shared molecular-weight engine.
4. Divide the basis-reactant amount by its balanced coefficient to obtain the reaction extent.
5. For each reactant and product, multiply reaction extent by the species coefficient to calculate the stoichiometric amount in moles.
6. Multiply each amount by its formula molar mass to calculate the corresponding mass in grams.
7. Report the balanced equation, input conversion, reaction extent, species masses, calculation steps, and limitations.

## Assumptions and limitations
- This is a mass-to-mass stoichiometry calculation, not a limiting-reagent calculation. It assumes all other reactants are available in the exact stoichiometric quantities required by the equation.
- The equation must already be balanced; this calculator validates atom balance but does not balance it automatically.
- Product masses are theoretical stoichiometric quantities. Actual yield, side reactions, incomplete conversion, and material loss are not modeled.
- Only neutral formulas supported by the shared ChemVerse formula parser are accepted. Ionic charges and redox half-reactions are unsupported.
- Mass input units are mg, g, and kg; output masses are reported in g.
- Molar masses inherit the shared RDKit representative atomic-weight source and its supported-element limitations.

## Reference examples
For `CaCO3 -> CaO + CO2`, using 10.0 g CaCO3:
- M(CaCO3) is approximately 100.086 g/mol; n(CaCO3) is approximately 0.09991 mol.
- The stoichiometric product masses are approximately 5.60 g CaO and 4.40 g CO2.
- The sum of theoretical product masses agrees with the input reactant mass within the precision of the shared molar-mass values.

For `2H2 + O2 -> 2H2O`, using 4.032 g H2:
- n(H2) is approximately 2.000 mol; reaction extent is approximately 1.000 mol.
- Required O2 mass is approximately 32.00 g.
- Theoretical H2O mass is approximately 36.03 g.
