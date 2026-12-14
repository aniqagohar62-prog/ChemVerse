"use client";

import Link from "next/link";
import { useState, type FormEvent } from "react";

type CalculatorCategory = "solution_chemistry" | "acid_base" | "stoichiometry" | "titration";
type Calculator = "molecular_weight" | "moles" | "limiting_reagent" | "excess_reagent" | "theoretical_yield" | "percentage_yield" | "balance_equation" | "mass_to_mass" | "molarity" | "molality" | "dilution" | "normality" | "percentage_concentration" | "mole_fraction" | "ppm_ppb" | "mass_concentration" | "solution_preparation" | "ph" | "poh" | "hydrogen_ion_concentration" | "hydroxide_ion_concentration" | "strong_acid_base" | "weak_acid_base" | "buffer_preparation" | "titration_acid_base" | "titration_molarity" | "titration_normality" | "equivalent_weight" | "titration_endpoint" | "titration_curve" | "unknown_concentration";
type MoleMode =
  | "mass_to_moles"
  | "moles_to_mass"
  | "particles_to_moles"
  | "moles_to_particles";

type MolecularWeightResult = {
  formula: string;
  element_counts: Record<string, number>;
  atomic_weight_contributions: Record<string, number>;
  molar_mass_g_mol: number;
  unit: string;
  calculation_steps: string[];
  atomic_weight_source: string;
  notes: string[];
};

type ReagentStoichiometryResult = {
  mode: "limiting_reagent" | "excess_reagent"; balanced_equation: string;
  limiting_reagents: string[]; reaction_extent_mol: number;
  reactants: { formula: string; coefficient: number; input_quantity: number; input_unit: string; amount_mol: number; molar_mass_g_mol: number; consumed_mol: number; remaining_mol: number; remaining_mass_g: number; is_limiting: boolean; is_excess: boolean }[];
  products: { formula: string; coefficient: number; theoretical_amount_mol: number; molar_mass_g_mol: number; theoretical_mass_g: number }[];
  calculation_steps: string[]; notes: string[];
};

type YieldResult = {
  mode: "theoretical_yield" | "percentage_yield"; balanced_equation: string; product_formula: string;
  limiting_reagents: string[]; reaction_extent_mol: number; theoretical_amount_mol: number;
  theoretical_mass_g: number; molar_mass_g_mol: number; actual_quantity: number | null;
  actual_unit: string | null; actual_amount_mol: number | null; percentage_yield: number | null;
  calculation_steps: string[]; notes: string[];
};
type MassToMassResult = {
  balanced_equation: string; basis_reactant: string; input_mass: number; input_mass_unit: string;
  input_mass_g: number; input_amount_mol: number; reaction_extent_mol: number;
  reactants: { formula: string; coefficient: number; amount_mol: number; molar_mass_g_mol: number; mass_g: number }[];
  products: { formula: string; coefficient: number; amount_mol: number; molar_mass_g_mol: number; mass_g: number }[];
  calculation_steps: string[]; notes: string[];
};
type EquationBalanceResult = {
  original_equation: string; balanced_equation: string;
  reactants: { formula: string; coefficient: number }[];
  products: { formula: string; coefficient: number }[];
  atom_counts: Record<string, { reactants: number; products: number }>;
  calculation_steps: string[]; notes: string[];
};

type MoleResult = {
  mode: MoleMode;
  formula: string | null;
  input_quantity: number;
  input_unit: string;
  result_quantity: number;
  result_unit: string;
  molar_mass_g_mol: number | null;
  calculation_steps: string[];
  constant_source: string;
  notes: string[];
};

type MolarityResult = {
  basis: "amount" | "mass"; formula: string | null; input_quantity: number;
  input_unit: string; volume: number; volume_unit: string; amount_mol: number;
  concentration_mol_l: number; concentration_mmol_l: number;
  molar_mass_g_mol: number | null; calculation_steps: string[];
  source: string; notes: string[];
};

type MolalityResult = {
  basis: "amount" | "mass"; formula: string | null; input_quantity: number;
  input_unit: string; solvent_mass: number; solvent_mass_unit: string;
  amount_mol: number; molality_mol_kg: number; molality_mmol_kg: number;
  molar_mass_g_mol: number | null; calculation_steps: string[];
  source: string; notes: string[];
};

type NormalityResult = {
  basis: "amount" | "mass"; formula: string | null; input_quantity: number;
  input_unit: string; amount_mol: number; n_factor: number; volume: number;
  volume_unit: string; molar_mass_g_mol: number | null; molarity_mol_l: number;
  normality_eq_l: number; normality_meq_l: number; calculation_steps: string[];
  source: string; notes: string[];
};

type MoleFractionInput = { name: string; amount: string; unit: string };
type MoleFractionResult = {
  components: { name: string; input_amount: number; input_unit: string; amount_mol: number; mole_fraction: number }[];
  total_amount_mol: number; fraction_sum: number; calculation_steps: string[]; notes: string[];
};

type PpmPpbResult = {
  basis: "mass_fraction" | "mass_volume"; solute_mass: number; solute_mass_unit: string;
  sample_quantity: number; sample_unit: string; solute_mass_mg: number;
  sample_normalized: number; normalized_sample_unit: string;
  ppm: number | null; ppb: number | null; concentration_mg_l: number | null;
  concentration_ug_l: number | null; calculation_steps: string[]; notes: string[];
};

type MassConcentrationResult = {
  solute_mass: number; solute_mass_unit: string; solution_volume: number;
  solution_volume_unit: string; solute_mass_g: number; solution_volume_l: number;
  concentration_g_l: number; concentration_mg_l: number; concentration_ug_l: number;
  concentration_kg_m3: number; concentration_mg_ml: number;
  concentration_ug_ml: number; concentration_g_ml: number;
  calculation_steps: string[]; notes: string[];
};

type SolutionPreparationResult = {
  mode: "solid" | "dilution"; formula: string | null;
  target_concentration: number; target_concentration_unit: string;
  final_volume: number; final_volume_unit: string;
  target_concentration_mol_l: number; final_volume_l: number;
  required_amount_mol: number; molar_mass_g_mol: number | null;
  required_mass_g: number | null; stock_concentration: number | null;
  stock_concentration_unit: string | null; stock_concentration_mol_l: number | null;
  stock_aliquot_l: number | null; stock_aliquot_ml: number | null;
  estimated_diluent_volume_l: number | null;
  calculation_steps: string[]; notes: string[];
};

type PercentageConcentrationResult = {
  concentration_type: "w_w" | "w_v" | "v_v"; percentage: number;
  solute_quantity: number; solute_unit: string; solution_quantity: number;
  solution_unit: string; solute_normalized: number; solution_normalized: number;
  normalized_unit: string; calculation_steps: string[]; notes: string[];
};

type DilutionResult = {
  solve_for: "c1" | "v1" | "c2" | "v2";
  solved_value: number; solved_unit: string;
  c1_mol_l: number; v1_l: number; c2_mol_l: number; v2_l: number;
  dilution_factor: number; solvent_volume_l: number;
  calculation_steps: string[]; notes: string[];
};

type AcidBaseResult = {
  kind: "ph" | "poh";
  input_concentration: number;
  input_unit: string;
  ion_concentration_mol_l: number;
  calculated_value: number;
  calculation_steps: string[];
  notes: string[];
};

type AdvancedAcidBaseResult = { kind: string; analytical_concentration_mol_l: number; equilibrium_constant?: number | null; equivalents_per_formula_unit?: number | null; ion_concentration_mol_l: number; undissociated_concentration_mol_l?: number | null; calculated_value: number; calculated_label: "pH" | "pOH"; dissociation_fraction?: number | null; calculation_steps: string[]; notes: string[]; };

type BufferPreparationResult = { buffer_type: "acidic" | "basic"; target_ph: number; pka: number; total_concentration_mol_l: number; final_volume_l: number; conjugate_pair_ratio: number; acid_form_concentration_mol_l: number; base_form_concentration_mol_l: number; acid_form_amount_mol: number; base_form_amount_mol: number; acid_form_molar_mass_g_mol: number | null; base_form_molar_mass_g_mol: number | null; acid_form_mass_g: number | null; base_form_mass_g: number | null; calculation_steps: string[]; preparation_instructions: string[]; notes: string[]; };

type IonConcentrationResult = {
  kind: "hydrogen_ion" | "hydroxide_ion";
  input_value: number;
  calculated_value: number;
  concentration_mol_l: number;
  concentration_mmol_l: number;
  concentration_umol_l: number;
  concentration_nmol_l: number;
  calculation_steps: string[];
  notes: string[];
};

const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://127.0.0.1:8000";

const examples = ["H2O", "C6H12O6", "Ca(OH)2", "CuSO4Â·5H2O"];

const modeLabels: Record<MoleMode, string> = {
  mass_to_moles: "Mass â†’ moles",
  moles_to_mass: "Moles â†’ mass",
  particles_to_moles: "Particles â†’ moles",
  moles_to_particles: "Moles â†’ particles",
};

const unitOptions: Record<MoleMode, string[]> = {
  mass_to_moles: ["mg", "g", "kg"],
  moles_to_mass: ["mol", "mmol", "umol"],
  particles_to_moles: ["particles"],
  moles_to_particles: ["mol", "mmol", "umol"],
};

function formatMolarMass(value: number): string {
  return new Intl.NumberFormat("en-US", {
    minimumFractionDigits: 3,
    maximumFractionDigits: 6,
  }).format(value);
}

function formatMoleValue(value: number, unit: string): string {
  if (
    unit === "particles" ||
    Math.abs(value) >= 1e7 ||
    (value !== 0 && Math.abs(value) < 1e-5)
  ) {
    return value.toExponential(6);
  }
  return new Intl.NumberFormat("en-US", {
    maximumFractionDigits: 9,
  }).format(value);
}

export default function ChemVerseCalculatorsPage() {
  const [category, setCategory] = useState<CalculatorCategory>("solution_chemistry");
  const [calculator, setCalculator] = useState<Calculator>("molarity");
  const [formula, setFormula] = useState("H2O");
  const [molecularResult, setMolecularResult] =
    useState<MolecularWeightResult | null>(null);
  const [moleResult, setMoleResult] = useState<MoleResult | null>(null);
  const [reagentEquation, setReagentEquation] = useState("2H2 + O2 -> 2H2O");
  const [reagentAmountsText, setReagentAmountsText] = useState(["H2, 4, mol", "O2, 1, mol"].join("\n"));
  const [reagentResult, setReagentResult] = useState<ReagentStoichiometryResult | null>(null);
  const [yieldProductFormula, setYieldProductFormula] = useState("H2O");
  const [actualYieldQuantity, setActualYieldQuantity] = useState("30");
  const [actualYieldUnit, setActualYieldUnit] = useState("g");
  const [yieldResult, setYieldResult] = useState<YieldResult | null>(null);
  const [balanceEquationInput, setBalanceEquationInput] = useState("H2 + O2 -> H2O");
  const [balanceResult, setBalanceResult] = useState<EquationBalanceResult | null>(null);
  const [massToMassEquation, setMassToMassEquation] = useState("CaCO3 -> CaO + CO2");
  const [massToMassBasisReactant, setMassToMassBasisReactant] = useState("CaCO3");
  const [massToMassInput, setMassToMassInput] = useState("10");
  const [massToMassUnit, setMassToMassUnit] = useState("g");
  const [massToMassResult, setMassToMassResult] = useState<MassToMassResult | null>(null);

  const [molarityResult, setMolarityResult] = useState<MolarityResult | null>(null);
  const [dilutionResult, setDilutionResult] = useState<DilutionResult | null>(null);
  const [molalityResult, setMolalityResult] = useState<MolalityResult | null>(null);
  const [normalityResult, setNormalityResult] = useState<NormalityResult | null>(null);
  const [normalityBasis, setNormalityBasis] = useState<"amount" | "mass">("amount");
  const [normalityQuantity, setNormalityQuantity] = useState("0.1");
  const [normalityUnit, setNormalityUnit] = useState("mol");
  const [normalityFactor, setNormalityFactor] = useState("2");
  const [normalityVolume, setNormalityVolume] = useState("1");
  const [normalityVolumeUnit, setNormalityVolumeUnit] = useState("L");
  const [percentageResult, setPercentageResult] = useState<PercentageConcentrationResult | null>(null);
  const [ppmPpbResult, setPpmPpbResult] = useState<PpmPpbResult | null>(null);
  const [massConcentrationResult, setMassConcentrationResult] = useState<MassConcentrationResult | null>(null);
  const [massConcentrationMass, setMassConcentrationMass] = useState("5");
  const [massConcentrationMassUnit, setMassConcentrationMassUnit] = useState("mg");
  const [massConcentrationVolume, setMassConcentrationVolume] = useState("2");
  const [massConcentrationVolumeUnit, setMassConcentrationVolumeUnit] = useState("L");
  const [solutionPreparationResult, setSolutionPreparationResult] = useState<SolutionPreparationResult | null>(null);
  const [acidBaseResult, setAcidBaseResult] = useState<AcidBaseResult | null>(null);
  const [acidBaseConcentration, setAcidBaseConcentration] = useState("0.001");
  const [acidBaseUnit, setAcidBaseUnit] = useState("M");
  const [ionConcentrationResult, setIonConcentrationResult] = useState<IonConcentrationResult | null>(null);
  const [ionConcentrationInput, setIonConcentrationInput] = useState("7");
  const [advancedAcidBaseResult, setAdvancedAcidBaseResult] = useState<AdvancedAcidBaseResult | null>(null);
  const [advancedKind, setAdvancedKind] = useState<"strong_acid" | "strong_base" | "weak_acid" | "weak_base">("strong_acid");
  const [advancedConcentration, setAdvancedConcentration] = useState("0.1");
  const [advancedUnit, setAdvancedUnit] = useState("M");
  const [advancedConstant, setAdvancedConstant] = useState("1.8e-5");
  const [advancedEquivalents, setAdvancedEquivalents] = useState("1");
  const [bufferResult, setBufferResult] = useState<BufferPreparationResult | null>(null);
  const [bufferType, setBufferType] = useState<"acidic" | "basic">("acidic");
  const [bufferTargetPh, setBufferTargetPh] = useState("4.76");
  const [bufferPka, setBufferPka] = useState("4.76");
  const [bufferTotalConcentration, setBufferTotalConcentration] = useState("0.1");
  const [bufferConcentrationUnit, setBufferConcentrationUnit] = useState("M");
  const [bufferFinalVolume, setBufferFinalVolume] = useState("1");
  const [bufferVolumeUnit, setBufferVolumeUnit] = useState("L");
  const [bufferAcidMolarMass, setBufferAcidMolarMass] = useState("");
  const [bufferBaseMolarMass, setBufferBaseMolarMass] = useState("");
  const [preparationMode, setPreparationMode] = useState<"solid" | "dilution">("solid");
  const [preparationFormula, setPreparationFormula] = useState("NaCl");
  const [preparationTargetConcentration, setPreparationTargetConcentration] = useState("0.1");
  const [preparationTargetUnit, setPreparationTargetUnit] = useState("M");
  const [preparationFinalVolume, setPreparationFinalVolume] = useState("1");
  const [preparationFinalVolumeUnit, setPreparationFinalVolumeUnit] = useState("L");
  const [preparationStockConcentration, setPreparationStockConcentration] = useState("1");
  const [preparationStockUnit, setPreparationStockUnit] = useState("M");
  const [ppmBasis, setPpmBasis] = useState<"mass_fraction" | "mass_volume">("mass_fraction");
  const [ppmSoluteMass, setPpmSoluteMass] = useState("1");
  const [ppmSoluteUnit, setPpmSoluteUnit] = useState("mg");
  const [ppmSampleQuantity, setPpmSampleQuantity] = useState("1");
  const [ppmSampleUnit, setPpmSampleUnit] = useState("kg");
  const [percentageType, setPercentageType] = useState<"w_w" | "w_v" | "v_v">("w_w");
  const [percentageSolute, setPercentageSolute] = useState("10");
  const [percentageSoluteUnit, setPercentageSoluteUnit] = useState("g");
  const [percentageSolution, setPercentageSolution] = useState("100");
  const [percentageSolutionUnit, setPercentageSolutionUnit] = useState("g");
  const [moleFractionResult, setMoleFractionResult] = useState<MoleFractionResult | null>(null);
  const [moleFractionComponents, setMoleFractionComponents] = useState<MoleFractionInput[]>([
    { name: "Component A", amount: "1", unit: "mol" },
    { name: "Component B", amount: "1", unit: "mol" },
  ]);
  const [molalityBasis, setMolalityBasis] = useState<"amount" | "mass">("amount");
  const [molalityQuantity, setMolalityQuantity] = useState("0.1");
  const [molalityUnit, setMolalityUnit] = useState("mol");
  const [solventMass, setSolventMass] = useState("0.5");
  const [solventMassUnit, setSolventMassUnit] = useState("kg");
  const [dilutionSolveFor, setDilutionSolveFor] = useState<"c1" | "v1" | "c2" | "v2">("c2");
  const [dilutionValues, setDilutionValues] = useState({ c1: "1", v1: "10", c2: "0.1", v2: "100" });
  const [dilutionConcentrationUnit, setDilutionConcentrationUnit] = useState("M");
  const [dilutionVolumeUnit, setDilutionVolumeUnit] = useState("mL");
  const [molarityBasis, setMolarityBasis] = useState<"amount" | "mass">("amount");
  const [molarityQuantity, setMolarityQuantity] = useState("0.1");
  const [molarityUnit, setMolarityUnit] = useState("mol");
  const [solutionVolume, setSolutionVolume] = useState("1");
  const [volumeUnit, setVolumeUnit] = useState("L");
  const [mode, setMode] = useState<MoleMode>("mass_to_moles");
  const [quantity, setQuantity] = useState("18.015");
  const [unit, setUnit] = useState("g");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [titrationFields, setTitrationFields] = useState<Record<string, string>>({
    analyte_concentration: "0.1", analyte_concentration_unit: "M", analyte_volume: "25", analyte_volume_unit: "mL",
    titrant_concentration: "0.1", titrant_concentration_unit: "M", analyte_equivalence_factor: "1",
    titrant_equivalence_factor: "1", titrant_added_volume: "25", titrant_added_volume_unit: "mL",
  });
  const titrationFieldDefinitions: Record<string, { key: string; label: string; kind?: "text" | "select"; options?: string[]; optional?: boolean }[]> = {
    titration_acid_base: [
      {key:"analyte_concentration",label:"Analyte concentration"},{key:"analyte_concentration_unit",label:"Concentration unit",kind:"select",options:["M","mM","uM"]},
      {key:"analyte_volume",label:"Analyte volume"},{key:"analyte_volume_unit",label:"Volume unit",kind:"select",options:["mL","L","uL"]},
      {key:"titrant_concentration",label:"Titrant concentration"},{key:"titrant_concentration_unit",label:"Titrant concentration unit",kind:"select",options:["M","mM","uM"]},
      {key:"analyte_equivalence_factor",label:"Analyte equivalence factor"},{key:"titrant_equivalence_factor",label:"Titrant equivalence factor"},
      {key:"titrant_added_volume",label:"Titrant volume added (optional)",optional:true},{key:"titrant_added_volume_unit",label:"Added volume unit",kind:"select",options:["mL","L","uL"]},
    ],
    titration_molarity: [{key:"amount",label:"Amount of solute"},{key:"amount_unit",label:"Amount unit",kind:"select",options:["mol","mmol","umol"]},{key:"solution_volume",label:"Final solution volume"},{key:"volume_unit",label:"Volume unit",kind:"select",options:["L","mL","uL"]}],
    titration_normality: [{key:"molarity",label:"Molarity"},{key:"molarity_unit",label:"Molarity unit",kind:"select",options:["M","mM","uM"]},{key:"n_factor",label:"Reaction-specific n-factor"}],
    equivalent_weight: [{key:"formula",label:"Chemical formula (optional)",kind:"text",optional:true},{key:"molar_mass",label:"Molar mass (g/mol, optional)",optional:true},{key:"n_factor",label:"Reaction-specific n-factor"}],
    titration_endpoint: [
      {key:"analyte_concentration",label:"Analyte concentration"},{key:"analyte_concentration_unit",label:"Concentration unit",kind:"select",options:["M","mM","uM"]},{key:"analyte_volume",label:"Analyte volume"},{key:"analyte_volume_unit",label:"Analyte volume unit",kind:"select",options:["mL","L","uL"]},
      {key:"titrant_concentration",label:"Titrant concentration"},{key:"titrant_concentration_unit",label:"Titrant concentration unit",kind:"select",options:["M","mM","uM"]},{key:"analyte_equivalence_factor",label:"Analyte equivalence factor"},{key:"titrant_equivalence_factor",label:"Titrant equivalence factor"},{key:"endpoint_volume",label:"Observed endpoint volume"},{key:"endpoint_volume_unit",label:"Endpoint volume unit",kind:"select",options:["mL","L","uL"]}],
    titration_curve: [{key:"curve_type",label:"Titration system",kind:"select",options:["strong_acid_strong_base","weak_acid_strong_base"]},{key:"analyte_concentration",label:"Analyte concentration"},{key:"analyte_concentration_unit",label:"Concentration unit",kind:"select",options:["M","mM","uM"]},{key:"analyte_volume",label:"Analyte volume"},{key:"analyte_volume_unit",label:"Analyte volume unit",kind:"select",options:["mL","L","uL"]},{key:"titrant_concentration",label:"Titrant concentration"},{key:"titrant_concentration_unit",label:"Titrant concentration unit",kind:"select",options:["M","mM","uM"]},{key:"ka",label:"Acid dissociation constant (Ka)"},{key:"points",label:"Number of curve points"}],
    unknown_concentration: [{key:"titrant_concentration",label:"Known titrant concentration"},{key:"titrant_concentration_unit",label:"Titrant concentration unit",kind:"select",options:["M","mM","uM"]},{key:"titrant_volume",label:"Titrant volume at equivalence"},{key:"titrant_volume_unit",label:"Titrant volume unit",kind:"select",options:["mL","L","uL"]},{key:"analyte_volume",label:"Unknown analyte aliquot volume"},{key:"analyte_volume_unit",label:"Analyte volume unit",kind:"select",options:["mL","L","uL"]},{key:"analyte_equivalence_factor",label:"Analyte equivalence factor"},{key:"titrant_equivalence_factor",label:"Titrant equivalence factor"}],
  };
  const [titrationResult, setTitrationResult] = useState<Record<string, unknown> | null>(null);

  const needsFormula = mode === "mass_to_moles" || mode === "moles_to_mass";
  const quantityLabel =
    mode === "mass_to_moles"
      ? "Sample mass"
      : mode === "particles_to_moles"
        ? "Number of particles"
        : "Amount of substance";

  function clearResults() {
    setMolecularResult(null);
    setMoleResult(null);
    setReagentResult(null);
    setYieldResult(null);
    setBalanceResult(null);
    setMassToMassResult(null);
    setMolarityResult(null);
    setDilutionResult(null);
    setMolalityResult(null);
    setNormalityResult(null);
    setPercentageResult(null);
    setMoleFractionResult(null);
    setPpmPpbResult(null);
    setMassConcentrationResult(null);
    setSolutionPreparationResult(null);
    setAcidBaseResult(null);
    setIonConcentrationResult(null);
    setAdvancedAcidBaseResult(null);
    setBufferResult(null);
    setTitrationResult(null);
    setError("");
  }

  function selectCalculator(next: Calculator) {
    setCalculator(next);
    clearResults();
  }

  function selectCategory(next: CalculatorCategory) {
    setCategory(next);
    clearResults();
    if (next === "solution_chemistry") setCalculator("molarity");
    else if (next === "acid_base") setCalculator("ph");
    else if (next === "stoichiometry") setCalculator("molecular_weight");
    else if (next === "titration") setCalculator("titration_acid_base");
  }

  function changeMode(nextMode: MoleMode) {
    setMode(nextMode);
    setUnit(unitOptions[nextMode][0]);
    setMoleResult(null);
    setError("");
    if (nextMode === "mass_to_moles") setQuantity("18.015");
    else if (nextMode === "moles_to_mass") setQuantity("1");
    else if (nextMode === "particles_to_moles") setQuantity("6.02214076e23");
    else setQuantity("1");
  }

  async function calculate(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setLoading(true);
    clearResults();

    try {
      if (category === "titration") {
        const endpoints: Record<string, string> = {
          titration_acid_base: "acid-base", titration_molarity: "molarity",
          titration_normality: "normality", equivalent_weight: "equivalent-weight",
          titration_endpoint: "endpoint-analysis", titration_curve: "curve",
          unknown_concentration: "unknown-concentration",
        };
        const definitions = titrationFieldDefinitions[calculator] ?? [];
        const body = Object.fromEntries(definitions.flatMap(({key, optional}) => {
          const raw = (titrationFields[key] ?? "").trim();
          if (!raw && optional) return [];
          if (!raw) throw new Error("Please complete the required field: " + key.replace(/_/g, " ") + ".");
          const isText = key.endsWith("_unit") || key === "formula" || key === "curve_type";
          const value = isText ? raw : Number(raw);
          if (!isText && !Number.isFinite(value)) throw new Error("Enter a valid number for " + key.replace(/_/g, " ") + ".");
          return [[key, value]];
        }));
        const response = await fetch(API_BASE_URL + "/api/v1/calculators/titration/" + endpoints[calculator], {
          method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body),
        });
        const payload = await response.json();
        if (!response.ok) throw new Error(typeof payload.detail === "string" ? payload.detail : JSON.stringify(payload.detail ?? payload));
        setTitrationResult(payload as Record<string, unknown>);
      } else if (calculator === "ph" || calculator === "poh") {
        const endpoint = calculator === "ph" ? "ph" : "poh";
        const response = await fetch(API_BASE_URL + "/api/v1/calculators/" + endpoint, {
          method: "POST", headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ concentration: Number(acidBaseConcentration), unit: acidBaseUnit }),
        });
        const payload = await response.json();
        if (!response.ok) {
          throw new Error(typeof payload.detail === "string" ? payload.detail : "Please enter a positive, finite ion concentration and a supported unit.");
        }
        setAcidBaseResult(payload as AcidBaseResult);
      } else if (calculator === "hydrogen_ion_concentration" || calculator === "hydroxide_ion_concentration") {
        const endpoint = calculator === "hydrogen_ion_concentration" ? "hydrogen-ion-concentration" : "hydroxide-ion-concentration";
        const response = await fetch(API_BASE_URL + "/api/v1/calculators/" + endpoint, {
          method: "POST", headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ value: Number(ionConcentrationInput) }),
        });
        const payload = await response.json();
        if (!response.ok) {
          throw new Error(typeof payload.detail === "string" ? payload.detail : "Please enter a finite pH or pOH value within the supported numeric range.");
        }
        setIonConcentrationResult(payload as IonConcentrationResult);
      } else if (calculator === "strong_acid_base" || calculator === "weak_acid_base") {
        const strong = calculator === "strong_acid_base";
        const response = await fetch(API_BASE_URL + "/api/v1/calculators/" + (strong ? "strong-acid-base" : "weak-acid-base"), {
          method: "POST", headers: { "Content-Type": "application/json" },
          body: JSON.stringify(strong
            ? { kind: advancedKind, concentration: Number(advancedConcentration), unit: advancedUnit, equivalents_per_formula_unit: Number(advancedEquivalents) }
            : { kind: advancedKind, concentration: Number(advancedConcentration), unit: advancedUnit, equilibrium_constant: Number(advancedConstant) }),
        });
        const payload = await response.json();
        if (!response.ok) throw new Error(typeof payload.detail === "string" ? payload.detail : "Please check the acid/base inputs and units.");
        setAdvancedAcidBaseResult(payload as AdvancedAcidBaseResult);
      } else if (calculator === "buffer_preparation") {
        const response = await fetch(API_BASE_URL + "/api/v1/calculators/buffer-preparation", {
          method: "POST", headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            buffer_type: bufferType, target_ph: Number(bufferTargetPh), pka: Number(bufferPka),
            total_concentration: Number(bufferTotalConcentration), concentration_unit: bufferConcentrationUnit,
            final_volume: Number(bufferFinalVolume), volume_unit: bufferVolumeUnit,
            ...(bufferAcidMolarMass.trim() && bufferBaseMolarMass.trim()
              ? { acid_form_molar_mass: Number(bufferAcidMolarMass), base_form_molar_mass: Number(bufferBaseMolarMass) }
              : {}),
          }),
        });
        const payload = await response.json();
        if (!response.ok) throw new Error(typeof payload.detail === "string" ? payload.detail : "Please check the target pH, pKa, concentration and final volume.");
        setBufferResult(payload as BufferPreparationResult);
      } else if (calculator === "molecular_weight") {
        const response = await fetch(
          API_BASE_URL + "/api/v1/calculators/molecular-weight",
          {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ formula }),
          },
        );
        const payload = await response.json();
        if (!response.ok) {
          throw new Error(
            typeof payload.detail === "string"
              ? payload.detail
              : "Please check the chemical formula and try again.",
          );
        }
        setMolecularResult(payload as MolecularWeightResult);
      } else if (calculator === "moles") {
        const response = await fetch(API_BASE_URL + "/api/v1/calculators/moles", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            mode,
            quantity: Number(quantity),
            unit,
            ...(needsFormula ? { formula } : {}),
          }),
        });
        const payload = await response.json();
        if (!response.ok) {
          throw new Error(
            typeof payload.detail === "string"
              ? payload.detail
              : "Please check the inputs and try again.",
          );
        }
        setMoleResult(payload as MoleResult);
      } else if (calculator === "limiting_reagent" || calculator === "excess_reagent") {
        const reactant_amounts = reagentAmountsText.split(String.fromCharCode(10)).map((line) => line.trim()).filter(Boolean).map((line) => {
          const parts = line.split(",").map((part) => part.trim());
          if (parts.length !== 3 || !parts[0] || !parts[1] || !parts[2]) {
            throw new Error("Enter one reactant per line using: formula, quantity, unit (for example: H2, 4, mol).");
          }
          const quantityValue = Number(parts[1]);
          if (!Number.isFinite(quantityValue) || quantityValue <= 0) {
            throw new Error("Each reactant quantity must be a positive finite number.");
          }
          return { formula: parts[0], quantity: quantityValue, unit: parts[2] };
        });
        const endpoint = calculator === "limiting_reagent" ? "limiting-reagent" : "excess-reagent";
        const response = await fetch(API_BASE_URL + "/api/v1/calculators/" + endpoint, {
          method: "POST", headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ equation: reagentEquation, reactant_amounts }),
        });
        const payload = await response.json();
        if (!response.ok) throw new Error(typeof payload.detail === "string" ? payload.detail : "Please check the balanced equation and every reactant amount.");
        setReagentResult(payload as ReagentStoichiometryResult);
      } else if (calculator === "theoretical_yield" || calculator === "percentage_yield") {
        const reactant_amounts = reagentAmountsText.split(String.fromCharCode(10)).map((line) => line.trim()).filter(Boolean).map((line) => {
          const parts = line.split(",").map((part) => part.trim());
          if (parts.length !== 3 || !parts[0] || !parts[1] || !parts[2]) throw new Error("Enter one reactant per line: formula, quantity, unit.");
          const quantityValue = Number(parts[1]);
          if (!Number.isFinite(quantityValue) || quantityValue <= 0) throw new Error("Each reactant quantity must be positive and finite.");
          return { formula: parts[0], quantity: quantityValue, unit: parts[2] };
        });
        const percentage = calculator === "percentage_yield";
        const response = await fetch(API_BASE_URL + "/api/v1/calculators/" + (percentage ? "percentage-yield" : "theoretical-yield"), {
          method: "POST", headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            equation: reagentEquation, reactant_amounts, product_formula: yieldProductFormula,
            ...(percentage ? { actual_quantity: Number(actualYieldQuantity), actual_unit: actualYieldUnit } : {}),
          }),
        });
        const payload = await response.json();
        if (!response.ok) throw new Error(typeof payload.detail === "string" ? payload.detail : "Please check the balanced equation, reactant quantities, and product formula.");
        setYieldResult(payload as YieldResult);
      } else if (calculator === "mass_to_mass") {
        const response = await fetch(API_BASE_URL + "/api/v1/calculators/mass-to-mass", {
          method: "POST", headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            equation: massToMassEquation,
            basis_reactant: massToMassBasisReactant,
            input_mass: Number(massToMassInput),
            input_mass_unit: massToMassUnit,
          }),
        });
        const payload = await response.json();
        if (!response.ok) throw new Error(typeof payload.detail === "string" ? payload.detail : "Please check the balanced equation, selected reactant, and mass.");
        setMassToMassResult(payload as MassToMassResult);
      } else if (calculator === "balance_equation") {
        const response = await fetch(API_BASE_URL + "/api/v1/calculators/balance-equation", {
          method: "POST", headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ equation: balanceEquationInput }),
        });
        const payload = await response.json();
        if (!response.ok) throw new Error(typeof payload.detail === "string" ? payload.detail : "Please check the chemical species in the equation.");
        setBalanceResult(payload as EquationBalanceResult);
      } else if (calculator === "molarity") {
        const response = await fetch(API_BASE_URL + "/api/v1/calculators/molarity", {
          method: "POST", headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            basis: molarityBasis, quantity: Number(molarityQuantity), unit: molarityUnit,
            volume: Number(solutionVolume), volume_unit: volumeUnit,
            ...(molarityBasis === "mass" ? { formula } : {}),
          }),
        });
        const payload = await response.json();
        if (!response.ok) {
          throw new Error(typeof payload.detail === "string" ? payload.detail : "Please check the solute amount, formula, and final solution volume.");
        }
        setMolarityResult(payload as MolarityResult);
      } else if (calculator === "molality") {
        const response = await fetch(API_BASE_URL + "/api/v1/calculators/molality", {
          method: "POST", headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            basis: molalityBasis, quantity: Number(molalityQuantity), unit: molalityUnit,
            solvent_mass: Number(solventMass), solvent_mass_unit: solventMassUnit,
            ...(molalityBasis === "mass" ? { formula } : {}),
          }),
        });
        const payload = await response.json();
        if (!response.ok) {
          throw new Error(typeof payload.detail === "string" ? payload.detail : "Please check the solute amount, formula, and solvent mass.");
        }
        setMolalityResult(payload as MolalityResult);
      } else if (calculator === "normality") {
        const response = await fetch(API_BASE_URL + "/api/v1/calculators/normality", {
          method: "POST", headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            basis: normalityBasis, quantity: Number(normalityQuantity), unit: normalityUnit,
            n_factor: Number(normalityFactor), volume: Number(normalityVolume),
            volume_unit: normalityVolumeUnit,
            ...(normalityBasis === "mass" ? { formula } : {}),
          }),
        });
        const payload = await response.json();
        if (!response.ok) {
          throw new Error(typeof payload.detail === "string" ? payload.detail : "Please check the solute, n-factor, and final solution volume.");
        }
        setNormalityResult(payload as NormalityResult);
      } else if (calculator === "percentage_concentration") {
        const response = await fetch(API_BASE_URL + "/api/v1/calculators/percentage-concentration", {
          method: "POST", headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            concentration_type: percentageType,
            solute_quantity: Number(percentageSolute), solute_unit: percentageSoluteUnit,
            solution_quantity: Number(percentageSolution), solution_unit: percentageSolutionUnit,
          }),
        });
        const payload = await response.json();
        if (!response.ok) {
          throw new Error(typeof payload.detail === "string" ? payload.detail : "Please check the solute and total solution quantities and units.");
        }
        setPercentageResult(payload as PercentageConcentrationResult);
      } else if (calculator === "mole_fraction") {
        const response = await fetch(API_BASE_URL + "/api/v1/calculators/mole-fraction", {
          method: "POST", headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            components: moleFractionComponents.map((item) => ({
              name: item.name, amount: Number(item.amount), unit: item.unit,
            })),
          }),
        });
        const payload = await response.json();
        if (!response.ok) {
          throw new Error(typeof payload.detail === "string" ? payload.detail : "Please check all mixture component names, amounts, and units.");
        }
        setMoleFractionResult(payload as MoleFractionResult);
      } else if (calculator === "ppm_ppb") {
        const response = await fetch(API_BASE_URL + "/api/v1/calculators/ppm-ppb", {
          method: "POST", headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            basis: ppmBasis, solute_mass: Number(ppmSoluteMass),
            solute_mass_unit: ppmSoluteUnit, sample_quantity: Number(ppmSampleQuantity),
            sample_unit: ppmSampleUnit,
          }),
        });
        const payload = await response.json();
        if (!response.ok) {
          throw new Error(typeof payload.detail === "string" ? payload.detail : "Please check the solute mass, sample quantity, and concentration basis.");
        }
        setPpmPpbResult(payload as PpmPpbResult);
      } else if (calculator === "solution_preparation") {
        const response = await fetch(API_BASE_URL + "/api/v1/calculators/solution-preparation", {
          method: "POST", headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            mode: preparationMode,
            target_concentration: Number(preparationTargetConcentration),
            target_concentration_unit: preparationTargetUnit,
            final_volume: Number(preparationFinalVolume),
            final_volume_unit: preparationFinalVolumeUnit,
            ...(preparationMode === "solid"
              ? { formula: preparationFormula }
              : { stock_concentration: Number(preparationStockConcentration), stock_concentration_unit: preparationStockUnit }),
          }),
        });
        const payload = await response.json();
        if (!response.ok) {
          throw new Error(typeof payload.detail === "string" ? payload.detail : "Please check the target concentration, final volume, and preparation inputs.");
        }
        setSolutionPreparationResult(payload as SolutionPreparationResult);
      } else if (calculator === "mass_concentration") {
        const response = await fetch(API_BASE_URL + "/api/v1/calculators/mass-concentration", {
          method: "POST", headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            solute_mass: Number(massConcentrationMass),
            solute_mass_unit: massConcentrationMassUnit,
            solution_volume: Number(massConcentrationVolume),
            solution_volume_unit: massConcentrationVolumeUnit,
          }),
        });
        const payload = await response.json();
        if (!response.ok) {
          throw new Error(typeof payload.detail === "string" ? payload.detail : "Please check the solute mass and final solution volume.");
        }
        setMassConcentrationResult(payload as MassConcentrationResult);
      } else {
        const response = await fetch(API_BASE_URL + "/api/v1/calculators/dilution", {
          method: "POST", headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            solve_for: dilutionSolveFor,
            c1: dilutionSolveFor === "c1" ? null : Number(dilutionValues.c1),
            v1: dilutionSolveFor === "v1" ? null : Number(dilutionValues.v1),
            c2: dilutionSolveFor === "c2" ? null : Number(dilutionValues.c2),
            v2: dilutionSolveFor === "v2" ? null : Number(dilutionValues.v2),
            concentration_unit: dilutionConcentrationUnit,
            volume_unit: dilutionVolumeUnit,
          }),
        });
        const payload = await response.json();
        if (!response.ok) {
          throw new Error(typeof payload.detail === "string" ? payload.detail : "Please check the dilution values and units.");
        }
        setDilutionResult(payload as DilutionResult);
      }
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "The calculation service could not be reached. Check that the API is running.",
      );
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="min-h-screen bg-slate-50 text-slate-900">
      <header className="border-b border-slate-200 bg-white">
        <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-4 px-6 py-4">
          <Link href="/" className="flex items-center gap-3" aria-label="ChemVerse home">
            <span className="flex h-10 w-10 items-center justify-center rounded-xl bg-slate-900 text-lg font-bold text-white">
              C
            </span>
            <span>
              <span className="block text-lg font-bold tracking-tight text-slate-950">
                ChemVerse
              </span>
              <span className="block text-xs text-slate-500">
                Chemistry â€¢ Research â€¢ Technology
              </span>
            </span>
          </Link>
          <span className="rounded-full border border-teal-200 bg-teal-50 px-3 py-1 text-xs font-semibold text-teal-800">
            Release 1 Â· Chemistry Calculators
          </span>
        </div>
      </header>

      <section className="mx-auto max-w-7xl px-6 pb-16 pt-10">
        <div className="mb-8 max-w-3xl">
          <p className="mb-3 text-sm font-semibold uppercase tracking-[0.18em] text-teal-700">
            ChemVerse essentials
          </p>
          <h1 className="text-4xl font-bold tracking-tight text-slate-950 sm:text-5xl">
            Chemistry calculators
          </h1>
          <p className="mt-4 text-lg leading-8 text-slate-600">
            Explore chemistry calculators by category: Solution Chemistry, Acid-Base Chemistry, Stoichiometry, and Titration. Select a category and then choose a calculator; results include calculation steps and scientific notes.
          </p>
        </div>

        <div className="mb-6 grid gap-4 md:grid-cols-2 xl:grid-cols-4" role="tablist" aria-label="Chemistry calculator categories">
          <button type="button" role="tab" aria-selected={category === "solution_chemistry"} onClick={() => selectCategory("solution_chemistry")}
            className={"rounded-2xl border p-5 text-left transition " + (category === "solution_chemistry" ? "border-teal-700 bg-teal-50 shadow-sm" : "border-slate-200 bg-white hover:border-teal-300")}>
            <span className="text-xs font-semibold uppercase tracking-wider text-teal-700">Category 01 | 9 tools</span><span className="mt-2 block text-xl font-semibold text-slate-950">Solution Chemistry</span><span className="mt-2 block text-sm leading-6 text-slate-600">Concentration, composition, dilution, and solution preparation calculators.</span>
          </button>
          <button type="button" role="tab" aria-selected={category === "acid_base"} onClick={() => selectCategory("acid_base")}
            className={"rounded-2xl border p-5 text-left transition " + (category === "acid_base" ? "border-teal-700 bg-teal-50 shadow-sm" : "border-slate-200 bg-white hover:border-teal-300")}>
            <span className="text-xs font-semibold uppercase tracking-wider text-teal-700">Category 02 | 7 tools</span><span className="mt-2 block text-xl font-semibold text-slate-950">Acid-Base Chemistry</span><span className="mt-2 block text-sm leading-6 text-slate-600">pH/pOH, ion concentrations, strong/weak acid-base and buffer preparation.</span>
          </button>
          <button type="button" role="tab" aria-selected={category === "stoichiometry"} onClick={() => selectCategory("stoichiometry")}
            className={"rounded-2xl border p-5 text-left transition " + (category === "stoichiometry" ? "border-teal-700 bg-teal-50 shadow-sm" : "border-slate-200 bg-white hover:border-teal-300")}>
            <span className="text-xs font-semibold uppercase tracking-wider text-teal-700">Category 03 | 8 tools</span><span className="mt-2 block text-xl font-semibold text-slate-950">Stoichiometry</span><span className="mt-2 block text-sm leading-6 text-slate-600">Molar mass, mole conversions, reagents, yield, equation balancing, and mass-to-mass calculations.</span>
          </button>
          <button type="button" role="tab" aria-selected={category === "titration"} onClick={() => selectCategory("titration")}
            className={"rounded-2xl border p-5 text-left transition " + (category === "titration" ? "border-teal-700 bg-teal-50 shadow-sm" : "border-slate-200 bg-white hover:border-teal-300")}>
            <span className="text-xs font-semibold uppercase tracking-wider text-teal-700">Category 04 | 7 tools</span><span className="mt-2 block text-xl font-semibold text-slate-950">Titration</span><span className="mt-2 block text-sm leading-6 text-slate-600">Acid-base titration, concentration, equivalent weight, endpoint analysis, and theoretical curves.</span>
          </button>
        </div>

        {category === "titration" && (
          <div className="mb-8 grid gap-3 sm:grid-cols-2 xl:grid-cols-3" role="tablist" aria-label="Titration calculators">
            {[["titration_acid_base","01","Acid-Base Titration","Calculate theoretical equivalence volume."],["titration_molarity","02","Molarity Determination","Determine molarity from amount and final volume."],["titration_normality","03","Normality Determination","Calculate equivalent concentration using n-factor."],["equivalent_weight","04","Equivalent Weight","Molar mass divided by reaction-specific n-factor."],["titration_endpoint","05","Titration Endpoint Analysis","Compare observed endpoint with equivalence volume."],["titration_curve","06","Titration Curve Generation","Generate theoretical pH versus titrant volume."],["unknown_concentration","07","Unknown Concentration","Determine analyte concentration from titration data."]].map(([id,num,title,desc]) => (
              <button key={id} type="button" role="tab" aria-selected={calculator === id} onClick={() => {
                const samples: Record<string, Record<string, string>> = {
                  titration_acid_base: {analyte_concentration:"0.1",analyte_concentration_unit:"M",analyte_volume:"25",analyte_volume_unit:"mL",titrant_concentration:"0.1",titrant_concentration_unit:"M",analyte_equivalence_factor:"1",titrant_equivalence_factor:"1",titrant_added_volume:"25",titrant_added_volume_unit:"mL"},
                  titration_molarity: {amount:"2",amount_unit:"mmol",solution_volume:"100",volume_unit:"mL"},
                  titration_normality: {molarity:"0.1",molarity_unit:"M",n_factor:"2"},
                  equivalent_weight: {formula:"H2SO4",n_factor:"2"},
                  titration_endpoint: {analyte_concentration:"0.1",analyte_concentration_unit:"M",analyte_volume:"25",analyte_volume_unit:"mL",titrant_concentration:"0.1",titrant_concentration_unit:"M",analyte_equivalence_factor:"1",titrant_equivalence_factor:"1",endpoint_volume:"25.1",endpoint_volume_unit:"mL"},
                  titration_curve: {curve_type:"strong_acid_strong_base",analyte_concentration:"0.1",analyte_concentration_unit:"M",analyte_volume:"25",analyte_volume_unit:"mL",titrant_concentration:"0.1",titrant_concentration_unit:"M",ka:"1.8e-5",points:"81"},
                  unknown_concentration: {titrant_concentration:"0.1",titrant_concentration_unit:"M",titrant_volume:"20",titrant_volume_unit:"mL",analyte_volume:"25",analyte_volume_unit:"mL",analyte_equivalence_factor:"1",titrant_equivalence_factor:"1"}
                };
                setTitrationFields(samples[id] ?? {});
                selectCalculator(id as Calculator);
              }} className={"rounded-xl border p-4 text-left transition " + (calculator === id ? "border-teal-700 bg-teal-50 shadow-sm" : "border-slate-200 bg-white hover:border-teal-300")}><span className="text-xs font-semibold uppercase tracking-wider text-teal-700">{num}</span><span className="mt-1 block font-semibold text-slate-950">{title}</span><span className="mt-1 block text-sm text-slate-600">{desc}</span></button>
            ))}
          </div>
        )}

        {category === "solution_chemistry" && (
          <div className="mb-8 grid gap-3 sm:grid-cols-2 xl:grid-cols-3" role="tablist" aria-label="Solution chemistry calculators">
            <button type="button" role="tab" aria-selected={calculator === "molarity"} onClick={() => selectCalculator("molarity")} className={"rounded-xl border p-4 text-left transition " + (calculator === "molarity" ? "border-teal-700 bg-teal-50 shadow-sm" : "border-slate-200 bg-white hover:border-teal-300")}><span className="text-xs font-semibold uppercase tracking-wider text-teal-700">01</span><span className="mt-1 block font-semibold text-slate-950">Molarity</span><span className="mt-1 block text-sm text-slate-600">Amount or mass per final solution volume.</span></button>
            <button type="button" role="tab" aria-selected={calculator === "molality"} onClick={() => selectCalculator("molality")} className={"rounded-xl border p-4 text-left transition " + (calculator === "molality" ? "border-teal-700 bg-teal-50 shadow-sm" : "border-slate-200 bg-white hover:border-teal-300")}><span className="text-xs font-semibold uppercase tracking-wider text-teal-700">02</span><span className="mt-1 block font-semibold text-slate-950">Molality</span><span className="mt-1 block text-sm text-slate-600">Moles of solute per kilogram of solvent.</span></button>
            <button type="button" role="tab" aria-selected={calculator === "normality"} onClick={() => selectCalculator("normality")} className={"rounded-xl border p-4 text-left transition " + (calculator === "normality" ? "border-teal-700 bg-teal-50 shadow-sm" : "border-slate-200 bg-white hover:border-teal-300")}><span className="text-xs font-semibold uppercase tracking-wider text-teal-700">03</span><span className="mt-1 block font-semibold text-slate-950">Normality</span><span className="mt-1 block text-sm text-slate-600">Equivalent concentration using a supplied n-factor.</span></button>
            <button type="button" role="tab" aria-selected={calculator === "dilution"} onClick={() => selectCalculator("dilution")} className={"rounded-xl border p-4 text-left transition " + (calculator === "dilution" ? "border-teal-700 bg-teal-50 shadow-sm" : "border-slate-200 bg-white hover:border-teal-300")}><span className="text-xs font-semibold uppercase tracking-wider text-teal-700">04</span><span className="mt-1 block font-semibold text-slate-950">Dilution</span><span className="mt-1 block text-sm text-slate-600">Solve C1, V1, C2, or V2.</span></button>
            <button type="button" role="tab" aria-selected={calculator === "percentage_concentration"} onClick={() => selectCalculator("percentage_concentration")} className={"rounded-xl border p-4 text-left transition " + (calculator === "percentage_concentration" ? "border-teal-700 bg-teal-50 shadow-sm" : "border-slate-200 bg-white hover:border-teal-300")}><span className="text-xs font-semibold uppercase tracking-wider text-teal-700">05</span><span className="mt-1 block font-semibold text-slate-950">Percentage concentration</span><span className="mt-1 block text-sm text-slate-600">% w/w, % w/v, and % v/v.</span></button>
            <button type="button" role="tab" aria-selected={calculator === "mole_fraction"} onClick={() => selectCalculator("mole_fraction")} className={"rounded-xl border p-4 text-left transition " + (calculator === "mole_fraction" ? "border-teal-700 bg-teal-50 shadow-sm" : "border-slate-200 bg-white hover:border-teal-300")}><span className="text-xs font-semibold uppercase tracking-wider text-teal-700">06</span><span className="mt-1 block font-semibold text-slate-950">Mole fraction</span><span className="mt-1 block text-sm text-slate-600">Component fractions in mixtures.</span></button>
            <button type="button" role="tab" aria-selected={calculator === "ppm_ppb"} onClick={() => selectCalculator("ppm_ppb")} className={"rounded-xl border p-4 text-left transition " + (calculator === "ppm_ppb" ? "border-teal-700 bg-teal-50 shadow-sm" : "border-slate-200 bg-white hover:border-teal-300")}><span className="text-xs font-semibold uppercase tracking-wider text-teal-700">07</span><span className="mt-1 block font-semibold text-slate-950">PPM and PPB</span><span className="mt-1 block text-sm text-slate-600">Mass fraction and mass/volume bases.</span></button>
            <button type="button" role="tab" aria-selected={calculator === "mass_concentration"} onClick={() => selectCalculator("mass_concentration")} className={"rounded-xl border p-4 text-left transition " + (calculator === "mass_concentration" ? "border-teal-700 bg-teal-50 shadow-sm" : "border-slate-200 bg-white hover:border-teal-300")}><span className="text-xs font-semibold uppercase tracking-wider text-teal-700">08</span><span className="mt-1 block font-semibold text-slate-950">Mass concentration</span><span className="mt-1 block text-sm text-slate-600">Mass of solute per final solution volume.</span></button>
            <button type="button" role="tab" aria-selected={calculator === "solution_preparation"} onClick={() => selectCalculator("solution_preparation")} className={"rounded-xl border p-4 text-left transition " + (calculator === "solution_preparation" ? "border-teal-700 bg-teal-50 shadow-sm" : "border-slate-200 bg-white hover:border-teal-300")}><span className="text-xs font-semibold uppercase tracking-wider text-teal-700">09</span><span className="mt-1 block font-semibold text-slate-950">Solution preparation</span><span className="mt-1 block text-sm text-slate-600">Prepare from a solid or stock solution.</span></button>
          </div>
        )}

        {category === "stoichiometry" && (
          <div className="mb-8 grid gap-3 sm:grid-cols-2" role="tablist" aria-label="Stoichiometry calculators">
            <button type="button" role="tab" aria-selected={calculator === "molecular_weight"} onClick={() => selectCalculator("molecular_weight")} className={"rounded-xl border p-4 text-left transition " + (calculator === "molecular_weight" ? "border-teal-700 bg-teal-50 shadow-sm" : "border-slate-200 bg-white hover:border-teal-300")}><span className="text-xs font-semibold uppercase tracking-wider text-teal-700">01</span><span className="mt-1 block font-semibold text-slate-950">Molecular Weight / Molar Mass</span><span className="mt-1 block text-sm text-slate-600">Calculate molar mass from a chemical formula.</span></button>
            <button type="button" role="tab" aria-selected={calculator === "moles"} onClick={() => selectCalculator("moles")} className={"rounded-xl border p-4 text-left transition " + (calculator === "moles" ? "border-teal-700 bg-teal-50 shadow-sm" : "border-slate-200 bg-white hover:border-teal-300")}><span className="text-xs font-semibold uppercase tracking-wider text-teal-700">02</span><span className="mt-1 block font-semibold text-slate-950">Mole Conversions</span><span className="mt-1 block text-sm text-slate-600">Convert between mass, moles, and particles.</span></button>
            <button type="button" role="tab" aria-selected={calculator === "limiting_reagent"} onClick={() => selectCalculator("limiting_reagent")} className={"rounded-xl border p-4 text-left transition " + (calculator === "limiting_reagent" ? "border-teal-700 bg-teal-50 shadow-sm" : "border-slate-200 bg-white hover:border-teal-300")}><span className="text-xs font-semibold uppercase tracking-wider text-teal-700">03</span><span className="mt-1 block font-semibold text-slate-950">Limiting Reagent</span><span className="mt-1 block text-sm text-slate-600">Identify the limiting reactant and theoretical product.</span></button>
            <button type="button" role="tab" aria-selected={calculator === "excess_reagent"} onClick={() => selectCalculator("excess_reagent")} className={"rounded-xl border p-4 text-left transition " + (calculator === "excess_reagent" ? "border-teal-700 bg-teal-50 shadow-sm" : "border-slate-200 bg-white hover:border-teal-300")}><span className="text-xs font-semibold uppercase tracking-wider text-teal-700">04</span><span className="mt-1 block font-semibold text-slate-950">Excess Reagent</span><span className="mt-1 block text-sm text-slate-600">Calculate how much reactant remains after reaction.</span></button>
            <button type="button" role="tab" aria-selected={calculator === "theoretical_yield"} onClick={() => selectCalculator("theoretical_yield")} className={"rounded-xl border p-4 text-left transition " + (calculator === "theoretical_yield" ? "border-teal-700 bg-teal-50 shadow-sm" : "border-slate-200 bg-white hover:border-teal-300")}><span className="text-xs font-semibold uppercase tracking-wider text-teal-700">05</span><span className="mt-1 block font-semibold text-slate-950">Theoretical Yield</span><span className="mt-1 block text-sm text-slate-600">Calculate maximum product from limiting reactant.</span></button>
            <button type="button" role="tab" aria-selected={calculator === "percentage_yield"} onClick={() => selectCalculator("percentage_yield")} className={"rounded-xl border p-4 text-left transition " + (calculator === "percentage_yield" ? "border-teal-700 bg-teal-50 shadow-sm" : "border-slate-200 bg-white hover:border-teal-300")}><span className="text-xs font-semibold uppercase tracking-wider text-teal-700">06</span><span className="mt-1 block font-semibold text-slate-950">Percentage Yield</span><span className="mt-1 block text-sm text-slate-600">Compare actual and theoretical product yield.</span></button>
            <button type="button" role="tab" aria-selected={calculator === "mass_to_mass"} onClick={() => selectCalculator("mass_to_mass")} className={"rounded-xl border p-4 text-left transition " + (calculator === "mass_to_mass" ? "border-teal-700 bg-teal-50 shadow-sm" : "border-slate-200 bg-white hover:border-teal-300")}><span className="text-xs font-semibold uppercase tracking-wider text-teal-700">08</span><span className="mt-1 block font-semibold text-slate-950">Reactant and Product Masses</span><span className="mt-1 block text-sm text-slate-600">Calculate required reactant and theoretical product masses from one known reactant mass.</span></button>
            <button type="button" role="tab" aria-selected={calculator === "balance_equation"} onClick={() => selectCalculator("balance_equation")} className={"rounded-xl border p-4 text-left transition " + (calculator === "balance_equation" ? "border-teal-700 bg-teal-50 shadow-sm" : "border-slate-200 bg-white hover:border-teal-300")}><span className="text-xs font-semibold uppercase tracking-wider text-teal-700">07</span><span className="mt-1 block font-semibold text-slate-950">Equation Balancing</span><span className="mt-1 block text-sm text-slate-600">Find smallest whole-number reaction coefficients.</span></button>
          </div>
        )}

        {category === "acid_base" && (
          <div className="mb-8 grid gap-3 sm:grid-cols-2" role="tablist" aria-label="Acid-base chemistry calculators">
            <button type="button" role="tab" aria-selected={calculator === "ph"} onClick={() => selectCalculator("ph")}
              className={"rounded-xl border p-4 text-left transition " + (calculator === "ph" ? "border-teal-700 bg-teal-50 shadow-sm" : "border-slate-200 bg-white hover:border-teal-300")}>
              <span className="text-xs font-semibold uppercase tracking-wider text-teal-700">01</span><span className="mt-1 block font-semibold text-slate-950">pH Calculator</span><span className="mt-1 block text-sm text-slate-600">Calculate pH from hydrogen-ion concentration [H+].</span>
            </button>
            <button type="button" role="tab" aria-selected={calculator === "poh"} onClick={() => selectCalculator("poh")}
              className={"rounded-xl border p-4 text-left transition " + (calculator === "poh" ? "border-teal-700 bg-teal-50 shadow-sm" : "border-slate-200 bg-white hover:border-teal-300")}>
              <span className="text-xs font-semibold uppercase tracking-wider text-teal-700">02</span><span className="mt-1 block font-semibold text-slate-950">pOH Calculator</span><span className="mt-1 block text-sm text-slate-600">Calculate pOH from hydroxide-ion concentration [OH-].</span>
            </button>
            <button type="button" role="tab" aria-selected={calculator === "hydrogen_ion_concentration"} onClick={() => selectCalculator("hydrogen_ion_concentration")}
              className={"rounded-xl border p-4 text-left transition " + (calculator === "hydrogen_ion_concentration" ? "border-teal-700 bg-teal-50 shadow-sm" : "border-slate-200 bg-white hover:border-teal-300")}>
              <span className="text-xs font-semibold uppercase tracking-wider text-teal-700">03</span><span className="mt-1 block font-semibold text-slate-950">Hydrogen Ion Concentration</span><span className="mt-1 block text-sm text-slate-600">Calculate [H+] from a pH value.</span>
            </button>
            <button type="button" role="tab" aria-selected={calculator === "strong_acid_base"} onClick={() => { setAdvancedKind("strong_acid"); selectCalculator("strong_acid_base"); }}
              className={"rounded-xl border p-4 text-left transition " + (calculator === "strong_acid_base" ? "border-teal-700 bg-teal-50 shadow-sm" : "border-slate-200 bg-white hover:border-teal-300")}>
              <span className="text-xs font-semibold uppercase tracking-wider text-teal-700">05</span><span className="mt-1 block font-semibold text-slate-950">Strong Acid / Base</span><span className="mt-1 block text-sm text-slate-600">Ideal complete-dissociation pH/pOH estimate.</span>
            </button>
            <button type="button" role="tab" aria-selected={calculator === "weak_acid_base"} onClick={() => { setAdvancedKind("weak_acid"); selectCalculator("weak_acid_base"); }}
              className={"rounded-xl border p-4 text-left transition " + (calculator === "weak_acid_base" ? "border-teal-700 bg-teal-50 shadow-sm" : "border-slate-200 bg-white hover:border-teal-300")}>
              <span className="text-xs font-semibold uppercase tracking-wider text-teal-700">06</span><span className="mt-1 block font-semibold text-slate-950">Weak Acid / Base Equilibrium</span><span className="mt-1 block text-sm text-slate-600">Monoprotic equilibrium using Ka or Kb.</span>
            </button>
            <button type="button" role="tab" aria-selected={calculator === "hydroxide_ion_concentration"} onClick={() => selectCalculator("hydroxide_ion_concentration")}
              className={"rounded-xl border p-4 text-left transition " + (calculator === "hydroxide_ion_concentration" ? "border-teal-700 bg-teal-50 shadow-sm" : "border-slate-200 bg-white hover:border-teal-300")}>
              <span className="text-xs font-semibold uppercase tracking-wider text-teal-700">04</span><span className="mt-1 block font-semibold text-slate-950">Hydroxide Ion Concentration</span><span className="mt-1 block text-sm text-slate-600">Calculate [OH-] from a pOH value.</span>
            </button>
            <button type="button" role="tab" aria-selected={calculator === "buffer_preparation"} onClick={() => selectCalculator("buffer_preparation")}
              className={"rounded-xl border p-4 text-left transition " + (calculator === "buffer_preparation" ? "border-teal-700 bg-teal-50 shadow-sm" : "border-slate-200 bg-white hover:border-teal-300")}>
              <span className="text-xs font-semibold uppercase tracking-wider text-teal-700">07</span><span className="mt-1 block font-semibold text-slate-950">Buffer Preparation</span><span className="mt-1 block text-sm text-slate-600">Calculate conjugate-pair amounts for a target pH and final volume.</span>
            </button>
          </div>
        )}

        <div className="grid gap-8 lg:grid-cols-[minmax(0,0.9fr)_minmax(0,1.1fr)]">
          <section className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
            {category === "titration" ? (
              <>
                <h2 className="text-xl font-semibold text-slate-950">{calculator === "titration_acid_base" ? "Acid-base titration" : calculator === "titration_molarity" ? "Molarity determination" : calculator === "titration_normality" ? "Normality determination" : calculator === "equivalent_weight" ? "Equivalent weight" : calculator === "titration_endpoint" ? "Titration endpoint analysis" : calculator === "titration_curve" ? "Titration curve generation" : "Unknown concentration determination"}</h2>
                <p className="mt-1 text-sm text-slate-500">Enter the values below. Choose the appropriate units and reaction-specific equivalence factors.</p>
                <form onSubmit={calculate} className="mt-6 space-y-5">
                  <div className="grid gap-4 sm:grid-cols-2">
                    {(titrationFieldDefinitions[calculator] ?? []).map((field) => (
                      <div key={field.key}>
                        <label htmlFor={"titration-" + field.key} className="mb-2 block text-sm font-medium text-slate-700">{field.label}</label>
                        {field.kind === "select" ? (
                          <select id={"titration-" + field.key} value={titrationFields[field.key] ?? field.options?.[0] ?? ""} onChange={(event) => { setTitrationFields((current) => ({...current,[field.key]:event.target.value})); setTitrationResult(null); setError(""); }} className="w-full rounded-xl border border-slate-300 bg-white px-3 py-3 text-slate-900">
                            {(field.options ?? []).map((option) => <option key={option} value={option}>{option === "strong_acid_strong_base" ? "Strong acid – strong base" : option === "weak_acid_strong_base" ? "Weak acid – strong base" : option}</option>)}
                          </select>
                        ) : (
                          <input id={"titration-" + field.key} type={field.kind === "text" ? "text" : "number"} min={field.kind === "text" ? undefined : "0"} step={field.key === "points" ? "1" : "any"} required={!field.optional} value={titrationFields[field.key] ?? ""} onChange={(event) => { setTitrationFields((current) => ({...current,[field.key]:event.target.value})); setTitrationResult(null); setError(""); }} placeholder={field.optional ? "Leave blank if not used" : "Enter " + field.label.toLowerCase()} className="w-full rounded-xl border border-slate-300 px-4 py-3 text-slate-900 outline-none focus:border-teal-600 focus:ring-2 focus:ring-teal-100" />
                        )}
                      </div>
                    ))}
                  </div>
                  {calculator === "equivalent_weight" && <p className="text-xs leading-5 text-slate-500">Enter either a chemical formula or a molar mass, not both. The n-factor must match the reaction.</p>}
                  {calculator === "titration_curve" && <p className="text-xs leading-5 text-slate-500">For a weak-acid/strong-base curve, enter the acid Ka. The model is theoretical and assumes ideal aqueous behavior at 25 °C.</p>}
                  <button type="submit" disabled={loading} className="flex w-full items-center justify-center rounded-xl bg-slate-900 px-5 py-3.5 text-sm font-semibold text-white hover:bg-teal-800 disabled:opacity-60">{loading ? "Calculating..." : "Run titration calculation"}</button>
                </form>
                <div className="mt-6 rounded-xl bg-slate-50 p-4"><h3 className="text-sm font-semibold text-slate-800">Scientific scope</h3><p className="mt-2 text-sm leading-6 text-slate-600">Equivalence point and observed endpoint are different. Equivalence factors and n-factors must be supplied for the reaction. Titration curves are theoretical ideal-aqueous models at 25 °C and currently support strong-acid/strong-base and monoprotic weak-acid/strong-base systems.</p></div>
              </>
            ) : calculator === "ph" || calculator === "poh" ? (
              <>
                <h2 className="text-xl font-semibold text-slate-950">{calculator === "ph" ? "pH calculator" : "pOH calculator"}</h2>
                <p className="mt-1 text-sm text-slate-500">{calculator === "ph" ? "Calculate pH from hydrogen-ion concentration [H+]." : "Calculate pOH from hydroxide-ion concentration [OH-]."}</p>
                <form onSubmit={calculate} className="mt-7 space-y-5">
                  <div>
                    <label htmlFor="acid-base-concentration" className="mb-2 block text-sm font-medium text-slate-700">{calculator === "ph" ? "Hydrogen-ion concentration [H+]" : "Hydroxide-ion concentration [OH-]"}</label>
                    <div className="grid grid-cols-[minmax(0,1fr)_110px] gap-3">
                      <input id="acid-base-concentration" type="number" min="0" step="any" required value={acidBaseConcentration}
                        onChange={(event) => { setAcidBaseConcentration(event.target.value); setAcidBaseResult(null); setError(""); }}
                        className="w-full rounded-xl border border-slate-300 px-4 py-3 text-slate-900 outline-none focus:border-teal-600 focus:ring-2 focus:ring-teal-100" />
                      <select value={acidBaseUnit} aria-label="Ion concentration unit"
                        onChange={(event) => { setAcidBaseUnit(event.target.value); setAcidBaseResult(null); setError(""); }}
                        className="w-full rounded-xl border border-slate-300 bg-white px-3 py-3 text-slate-900">
                        <option value="M">M (mol/L)</option><option value="mM">mM</option><option value="uM">uM</option><option value="nM">nM</option>
                      </select>
                    </div>
                    <p className="mt-2 text-xs text-slate-500">Enter a positive concentration. The value is converted to mol/L before applying the logarithm.</p>
                  </div>
                  <button type="submit" disabled={loading || !acidBaseConcentration.trim()}
                    className="flex w-full items-center justify-center rounded-xl bg-slate-900 px-5 py-3.5 text-sm font-semibold text-white transition hover:bg-teal-800 disabled:cursor-not-allowed disabled:opacity-60">
                    {loading ? "Calculating..." : calculator === "ph" ? "Calculate pH" : "Calculate pOH"}
                  </button>
                </form>
                <div className="mt-7 rounded-xl bg-slate-50 p-4">
                  <h3 className="text-sm font-semibold text-slate-800">Equation used</h3>
                  <p className="mt-2 text-sm text-slate-700">{calculator === "ph" ? "pH = -log10([H+])" : "pOH = -log10([OH-])"}</p>
                  <p className="mt-2 text-xs leading-5 text-slate-500">The logarithm uses the ion concentration expressed in mol/L. Thermodynamic pH and pOH are defined using activity; this tool uses concentration as an approximation.</p>
                </div>
              </>
            ) : calculator === "hydrogen_ion_concentration" || calculator === "hydroxide_ion_concentration" ? (
              <>
                <h2 className="text-xl font-semibold text-slate-950">{calculator === "hydrogen_ion_concentration" ? "Hydrogen ion concentration calculator" : "Hydroxide ion concentration calculator"}</h2>
                <p className="mt-1 text-sm text-slate-500">{calculator === "hydrogen_ion_concentration" ? "Estimate hydrogen-ion concentration from pH." : "Estimate hydroxide-ion concentration from pOH."}</p>
                <form onSubmit={calculate} className="mt-7 space-y-5">
                  <div>
                    <label htmlFor="ion-concentration-input" className="mb-2 block text-sm font-medium text-slate-700">{calculator === "hydrogen_ion_concentration" ? "pH value" : "pOH value"}</label>
                    <input id="ion-concentration-input" type="number" step="any" required value={ionConcentrationInput}
                      onChange={(event) => { setIonConcentrationInput(event.target.value); setIonConcentrationResult(null); setError(""); }}
                      className="w-full rounded-xl border border-slate-300 px-4 py-3 text-slate-900 outline-none focus:border-teal-600 focus:ring-2 focus:ring-teal-100" />
                    <p className="mt-2 text-xs text-slate-500">Enter a finite pH/pOH value. The result is estimated assuming the relevant activity coefficient is approximately 1.</p>
                  </div>
                  <button type="submit" disabled={loading || !ionConcentrationInput.trim()}
                    className="flex w-full items-center justify-center rounded-xl bg-slate-900 px-5 py-3.5 text-sm font-semibold text-white transition hover:bg-teal-800 disabled:cursor-not-allowed disabled:opacity-60">
                    {loading ? "Calculating..." : calculator === "hydrogen_ion_concentration" ? "Calculate [H+]" : "Calculate [OH-]"}
                  </button>
                </form>
                <div className="mt-7 rounded-xl bg-slate-50 p-4">
                  <h3 className="text-sm font-semibold text-slate-800">Equation used</h3>
                  <p className="mt-2 text-sm text-slate-700">{calculator === "hydrogen_ion_concentration" ? "[H+] = 10^(-pH)" : "[OH-] = 10^(-pOH)"}</p>
                  <p className="mt-2 text-xs leading-5 text-slate-500">The inverse logarithmic relation yields activity for thermodynamic pH/pOH. This calculator estimates concentration by assuming an activity coefficient of approximately 1.</p>
                </div>
              </>
            ) : calculator === "strong_acid_base" || calculator === "weak_acid_base" ? (
              <>
                <h2 className="text-xl font-semibold text-slate-950">{calculator === "strong_acid_base" ? "Strong acid/base calculator" : "Weak acid/base equilibrium calculator"}</h2>
                <p className="mt-1 text-sm text-slate-500">Calculate {calculator === "strong_acid_base" ? "ideal pH or pOH assuming complete dissociation." : "pH or pOH using the exact quadratic solution for one monoprotic equilibrium."}</p>
                <form onSubmit={calculate} className="mt-6 space-y-4">
                  <div><label className="mb-2 block text-sm font-medium text-slate-700">System</label>
                    <select value={advancedKind} onChange={(e) => { const v=e.target.value as typeof advancedKind; setAdvancedKind(v); setAdvancedAcidBaseResult(null); }}
                      className="w-full rounded-xl border border-slate-300 bg-white px-3 py-3 text-slate-900">
                      { (calculator === "strong_acid_base" ? [["strong_acid","Strong acid"],["strong_base","Strong base"]] : [["weak_acid","Weak monoprotic acid"],["weak_base","Weak monoprotic base"]]).map(([v,l]) => <option key={v} value={v}>{l}</option>) }
                    </select>
                  </div>
                  <div><label htmlFor="advanced-concentration" className="mb-2 block text-sm font-medium text-slate-700">Analytical concentration</label>
                    <div className="grid grid-cols-[minmax(0,1fr)_110px] gap-3">
                      <input id="advanced-concentration" type="number" min="0" step="any" required value={advancedConcentration} onChange={(e) => setAdvancedConcentration(e.target.value)} className="w-full rounded-xl border border-slate-300 px-4 py-3 text-slate-900" />
                      <select value={advancedUnit} onChange={(e) => setAdvancedUnit(e.target.value)} className="w-full rounded-xl border border-slate-300 bg-white px-3 py-3 text-slate-900"><option>M</option><option>mM</option><option>uM</option><option>nM</option></select>
                    </div>
                  </div>
                  {calculator === "strong_acid_base" ? (
                    <div><label htmlFor="advanced-equivalents" className="mb-2 block text-sm font-medium text-slate-700">Ion equivalents per formula unit</label><input id="advanced-equivalents" type="number" min="0" step="any" required value={advancedEquivalents} onChange={(e) => setAdvancedEquivalents(e.target.value)} className="w-full rounded-xl border border-slate-300 px-4 py-3 text-slate-900" /><p className="mt-1 text-xs text-slate-500">Enter the stoichiometric number of H+ or OH- equivalents released per formula unit.</p></div>
                  ) : (
                    <div><label htmlFor="advanced-ka-kb" className="mb-2 block text-sm font-medium text-slate-700">{advancedKind === "weak_acid" ? "Acid dissociation constant (Ka)" : "Base dissociation constant (Kb)"}</label><input id="advanced-ka-kb" type="number" min="0" step="any" required value={advancedConstant} onChange={(e) => setAdvancedConstant(e.target.value)} className="w-full rounded-xl border border-slate-300 px-4 py-3 text-slate-900" /></div>
                  )}
                  <button type="submit" disabled={loading || !advancedConcentration.trim()} className="flex w-full items-center justify-center rounded-xl bg-slate-900 px-5 py-3.5 text-sm font-semibold text-white hover:bg-teal-800 disabled:opacity-60">{loading ? "Calculating..." : "Calculate equilibrium"}</button>
                </form>
                <div className="mt-6 rounded-xl bg-slate-50 p-4"><h3 className="text-sm font-semibold text-slate-800">Model</h3><p className="mt-2 text-sm text-slate-700">{calculator === "strong_acid_base" ? "[H+] or [OH-] = analytical concentration × equivalents; pH/pOH = -log10(ion concentration)." : "Ka or Kb = x²/(C - x); solve the quadratic for x, then pH/pOH = -log10(x)."}</p></div>
              </>
            ) : calculator === "buffer_preparation" ? (
              <>
                <h2 className="text-xl font-semibold text-slate-950">Buffer preparation calculator</h2>
                <p className="mt-1 text-sm text-slate-500">Calculate the conjugate-pair composition for a target pH, total buffer concentration and final volume.</p>
                <div className="mt-5 grid grid-cols-2 gap-2">
                  <button type="button" onClick={() => { setBufferType("acidic"); setBufferResult(null); }} aria-pressed={bufferType === "acidic"} className={"rounded-xl border px-4 py-3 text-sm font-semibold " + (bufferType === "acidic" ? "border-teal-700 bg-teal-50 text-teal-900" : "border-slate-200 text-slate-600")}>Acidic buffer</button>
                  <button type="button" onClick={() => { setBufferType("basic"); setBufferResult(null); }} aria-pressed={bufferType === "basic"} className={"rounded-xl border px-4 py-3 text-sm font-semibold " + (bufferType === "basic" ? "border-teal-700 bg-teal-50 text-teal-900" : "border-slate-200 text-slate-600")}>Basic buffer</button>
                </div>
                <form onSubmit={calculate} className="mt-6 space-y-5">
                  <div><label htmlFor="buffer-target-ph" className="mb-2 block text-sm font-medium text-slate-700">Target pH</label><input id="buffer-target-ph" type="number" step="any" required value={bufferTargetPh} onChange={(e) => setBufferTargetPh(e.target.value)} className="w-full rounded-xl border border-slate-300 px-4 py-3 text-slate-900" /></div>
                  <div><label htmlFor="buffer-pka" className="mb-2 block text-sm font-medium text-slate-700">{bufferType === "acidic" ? "Weak acid pKa" : "Conjugate acid pKa (BH+)"} </label><input id="buffer-pka" type="number" step="any" required value={bufferPka} onChange={(e) => setBufferPka(e.target.value)} className="w-full rounded-xl border border-slate-300 px-4 py-3 text-slate-900" /><p className="mt-1 text-xs text-slate-500">{bufferType === "acidic" ? "Enter the pKa of HA." : "For a basic buffer, enter the pKa of the conjugate acid BH+, not the pKb of the weak base."}</p></div>
                  <div><label htmlFor="buffer-total-concentration" className="mb-2 block text-sm font-medium text-slate-700">Total buffer concentration ([acid form] + [base form])</label><div className="grid grid-cols-[minmax(0,1fr)_110px] gap-3"><input id="buffer-total-concentration" type="number" min="0" step="any" required value={bufferTotalConcentration} onChange={(e) => setBufferTotalConcentration(e.target.value)} className="w-full rounded-xl border border-slate-300 px-4 py-3 text-slate-900" /><select value={bufferConcentrationUnit} onChange={(e) => setBufferConcentrationUnit(e.target.value)} className="w-full rounded-xl border border-slate-300 bg-white px-3 py-3 text-slate-900"><option value="M">M</option><option value="mM">mM</option></select></div></div>
                  <div><label htmlFor="buffer-final-volume" className="mb-2 block text-sm font-medium text-slate-700">Final buffer volume</label><div className="grid grid-cols-[minmax(0,1fr)_110px] gap-3"><input id="buffer-final-volume" type="number" min="0" step="any" required value={bufferFinalVolume} onChange={(e) => setBufferFinalVolume(e.target.value)} className="w-full rounded-xl border border-slate-300 px-4 py-3 text-slate-900" /><select value={bufferVolumeUnit} onChange={(e) => setBufferVolumeUnit(e.target.value)} className="w-full rounded-xl border border-slate-300 bg-white px-3 py-3 text-slate-900"><option value="L">L</option><option value="mL">mL</option></select></div></div>
                  <div className="rounded-xl border border-slate-200 p-4"><p className="text-sm font-semibold text-slate-800">Optional mass calculation</p><p className="mt-1 text-xs text-slate-500">Enter both component molar masses (g/mol) to calculate theoretical masses. Leave both blank to receive amounts in moles only.</p><div className="mt-3 grid gap-3 sm:grid-cols-2"><div><label htmlFor="buffer-acid-mw" className="mb-1 block text-xs font-medium text-slate-600">{bufferType === "acidic" ? "Weak acid MW (g/mol)" : "Conjugate acid MW (g/mol)"}</label><input id="buffer-acid-mw" type="number" min="0" step="any" value={bufferAcidMolarMass} onChange={(e) => setBufferAcidMolarMass(e.target.value)} className="w-full rounded-lg border border-slate-300 px-3 py-2 text-slate-900" /></div><div><label htmlFor="buffer-base-mw" className="mb-1 block text-xs font-medium text-slate-600">{bufferType === "acidic" ? "Conjugate base MW (g/mol)" : "Weak base MW (g/mol)"}</label><input id="buffer-base-mw" type="number" min="0" step="any" value={bufferBaseMolarMass} onChange={(e) => setBufferBaseMolarMass(e.target.value)} className="w-full rounded-lg border border-slate-300 px-3 py-2 text-slate-900" /></div></div></div>
                  <button type="submit" disabled={loading || !bufferTargetPh.trim() || !bufferPka.trim() || !bufferTotalConcentration.trim() || !bufferFinalVolume.trim() || (!!bufferAcidMolarMass.trim() !== !!bufferBaseMolarMass.trim())} className="flex w-full items-center justify-center rounded-xl bg-slate-900 px-5 py-3.5 text-sm font-semibold text-white hover:bg-teal-800 disabled:cursor-not-allowed disabled:opacity-60">{loading ? "Calculating..." : "Calculate buffer preparation"}</button>
                </form>
                <div className="mt-6 rounded-xl bg-slate-50 p-4"><h3 className="text-sm font-semibold text-slate-800">Equation used</h3><p className="mt-2 text-sm text-slate-700">pH = pKa + log10([conjugate base]/[weak acid])</p><p className="mt-2 text-xs leading-5 text-slate-500">For a basic buffer, the conjugate acid BH+ is treated as the acid form and the weak base B as the base form.</p></div>
              </>
            ) : calculator === "solution_preparation" ? (
              <>
                <h2 className="text-xl font-semibold text-slate-950">Solution preparation calculator</h2>
                <p className="mt-1 text-sm text-slate-500">Calculate the required solid solute mass or stock-solution aliquot for a target molarity.</p>
                <div className="mt-5 grid grid-cols-2 gap-2">
                  <button type="button" onClick={() => { setPreparationMode("solid"); setSolutionPreparationResult(null); setError(""); }}
                    aria-pressed={preparationMode === "solid"}
                    className={"rounded-xl border px-4 py-3 text-sm font-semibold " + (preparationMode === "solid" ? "border-teal-700 bg-teal-50 text-teal-900" : "border-slate-200 text-slate-600")}>From solid solute</button>
                  <button type="button" onClick={() => { setPreparationMode("dilution"); setSolutionPreparationResult(null); setError(""); }}
                    aria-pressed={preparationMode === "dilution"}
                    className={"rounded-xl border px-4 py-3 text-sm font-semibold " + (preparationMode === "dilution" ? "border-teal-700 bg-teal-50 text-teal-900" : "border-slate-200 text-slate-600")}>From stock solution</button>
                </div>
                <form onSubmit={calculate} className="mt-6 space-y-5">
                  {preparationMode === "solid" ? (
                    <div>
                      <label htmlFor="preparation-formula" className="mb-2 block text-sm font-medium text-slate-700">Solid solute chemical formula</label>
                      <input id="preparation-formula" type="text" required maxLength={256} value={preparationFormula}
                        onChange={(event) => { setPreparationFormula(event.target.value); setSolutionPreparationResult(null); }}
                        placeholder="e.g. NaCl" autoComplete="off" spellCheck={false}
                        className="w-full rounded-xl border border-slate-300 px-4 py-3 text-slate-900" />
                      <p className="mt-2 text-xs text-slate-500">Molar mass is calculated from the entered formula.</p>
                    </div>
                  ) : (
                    <div>
                      <label htmlFor="preparation-stock" className="mb-2 block text-sm font-medium text-slate-700">Stock-solution concentration</label>
                      <div className="grid grid-cols-[minmax(0,1fr)_110px] gap-3">
                        <input id="preparation-stock" type="number" min="0" step="any" required value={preparationStockConcentration}
                          onChange={(event) => { setPreparationStockConcentration(event.target.value); setSolutionPreparationResult(null); }}
                          className="w-full rounded-xl border border-slate-300 px-4 py-3 text-slate-900" />
                        <select value={preparationStockUnit} aria-label="Stock concentration unit"
                          onChange={(event) => { setPreparationStockUnit(event.target.value); setSolutionPreparationResult(null); }}
                          className="w-full rounded-xl border border-slate-300 bg-white px-3 py-3 text-slate-900">
                          <option value="M">M</option><option value="mM">mM</option><option value="uM">ÂµM</option>
                        </select>
                      </div>
                    </div>
                  )}
                  <div>
                    <label htmlFor="preparation-target" className="mb-2 block text-sm font-medium text-slate-700">Target concentration</label>
                    <div className="grid grid-cols-[minmax(0,1fr)_110px] gap-3">
                      <input id="preparation-target" type="number" min="0" step="any" required value={preparationTargetConcentration}
                        onChange={(event) => { setPreparationTargetConcentration(event.target.value); setSolutionPreparationResult(null); }}
                        className="w-full rounded-xl border border-slate-300 px-4 py-3 text-slate-900" />
                      <select value={preparationTargetUnit} aria-label="Target concentration unit"
                        onChange={(event) => { setPreparationTargetUnit(event.target.value); setSolutionPreparationResult(null); }}
                        className="w-full rounded-xl border border-slate-300 bg-white px-3 py-3 text-slate-900">
                        <option value="M">M</option><option value="mM">mM</option><option value="uM">ÂµM</option>
                      </select>
                    </div>
                  </div>
                  <div>
                    <label htmlFor="preparation-volume" className="mb-2 block text-sm font-medium text-slate-700">Final solution volume</label>
                    <div className="grid grid-cols-[minmax(0,1fr)_110px] gap-3">
                      <input id="preparation-volume" type="number" min="0" step="any" required value={preparationFinalVolume}
                        onChange={(event) => { setPreparationFinalVolume(event.target.value); setSolutionPreparationResult(null); }}
                        className="w-full rounded-xl border border-slate-300 px-4 py-3 text-slate-900" />
                      <select value={preparationFinalVolumeUnit} aria-label="Final solution volume unit"
                        onChange={(event) => { setPreparationFinalVolumeUnit(event.target.value); setSolutionPreparationResult(null); }}
                        className="w-full rounded-xl border border-slate-300 bg-white px-3 py-3 text-slate-900">
                        <option value="mL">mL</option><option value="L">L</option>
                      </select>
                    </div>
                  </div>
                  <button type="submit" disabled={loading || !preparationTargetConcentration.trim() || !preparationFinalVolume.trim() || (preparationMode === "solid" ? !preparationFormula.trim() : !preparationStockConcentration.trim())}
                    className="flex w-full items-center justify-center rounded-xl bg-slate-900 px-5 py-3.5 text-sm font-semibold text-white transition hover:bg-teal-800 disabled:cursor-not-allowed disabled:opacity-60">
                    {loading ? "Calculatingâ€¦" : "Calculate preparation"}
                  </button>
                </form>
                <div className="mt-7 rounded-xl bg-slate-50 p-4">
                  <h3 className="text-sm font-semibold text-slate-800">Preparation basis</h3>
                  <p className="mt-2 text-sm text-slate-700">{preparationMode === "solid" ? "n = C Ã— V; m = n Ã— Máµ£" : "Câ‚ Ã— Vâ‚ = Câ‚‚ Ã— Vâ‚‚"}</p>
                  <p className="mt-2 text-xs leading-5 text-slate-500">Always make up to the specified final solution volume. Do not add the calculated solvent difference as though volumes were perfectly additive.</p>
                </div>
              </>
            ) : calculator === "mass_concentration" ? (
              <>
                <h2 className="text-xl font-semibold text-slate-950">Mass concentration calculator</h2>
                <p className="mt-1 text-sm text-slate-500">Calculate the mass of solute per final total solution volume, with equivalent units.</p>
                <form onSubmit={calculate} className="mt-6 space-y-5">
                  <div>
                    <label htmlFor="mass-concentration-solute" className="mb-2 block text-sm font-medium text-slate-700">Mass of solute</label>
                    <div className="grid grid-cols-[minmax(0,1fr)_110px] gap-3">
                      <input id="mass-concentration-solute" type="number" min="0" step="any" required value={massConcentrationMass}
                        onChange={(event) => { setMassConcentrationMass(event.target.value); setMassConcentrationResult(null); setError(""); }}
                        className="w-full rounded-xl border border-slate-300 px-4 py-3 text-slate-900" />
                      <select value={massConcentrationMassUnit} aria-label="Solute mass unit"
                        onChange={(event) => { setMassConcentrationMassUnit(event.target.value); setMassConcentrationResult(null); }}
                        className="w-full rounded-xl border border-slate-300 bg-white px-3 py-3 text-slate-900">
                        <option value="ng">ng</option><option value="ug">Âµg</option><option value="mg">mg</option><option value="g">g</option><option value="kg">kg</option>
                      </select>
                    </div>
                  </div>
                  <div>
                    <label htmlFor="mass-concentration-volume" className="mb-2 block text-sm font-medium text-slate-700">Final total solution volume</label>
                    <div className="grid grid-cols-[minmax(0,1fr)_110px] gap-3">
                      <input id="mass-concentration-volume" type="number" min="0" step="any" required value={massConcentrationVolume}
                        onChange={(event) => { setMassConcentrationVolume(event.target.value); setMassConcentrationResult(null); setError(""); }}
                        className="w-full rounded-xl border border-slate-300 px-4 py-3 text-slate-900" />
                      <select value={massConcentrationVolumeUnit} aria-label="Final solution volume unit"
                        onChange={(event) => { setMassConcentrationVolumeUnit(event.target.value); setMassConcentrationResult(null); }}
                        className="w-full rounded-xl border border-slate-300 bg-white px-3 py-3 text-slate-900">
                        <option value="uL">ÂµL</option><option value="mL">mL</option><option value="L">L</option>
                      </select>
                    </div>
                  </div>
                  <button type="submit" disabled={loading || !massConcentrationMass.trim() || !massConcentrationVolume.trim()}
                    className="flex w-full items-center justify-center rounded-xl bg-slate-900 px-5 py-3.5 text-sm font-semibold text-white transition hover:bg-teal-800 disabled:cursor-not-allowed disabled:opacity-60">
                    {loading ? "Calculatingâ€¦" : "Calculate mass concentration"}
                  </button>
                </form>
                <div className="mt-7 rounded-xl bg-slate-50 p-4">
                  <h3 className="text-sm font-semibold text-slate-800">Equation used</h3>
                  <p className="mt-2 text-sm text-slate-700">Mass concentration = mass of solute / final total solution volume</p>
                  <p className="mt-2 text-xs leading-5 text-slate-500">The result is a mass-per-volume quantity. It is not molarity or a dimensionless ppm/ppb value.</p>
                </div>
              </>
            ) : calculator === "molecular_weight" ? (
              <>
                <div className="mb-6">
                  <h2 className="text-xl font-semibold text-slate-950">
                    Molecular weight calculator
                  </h2>
                  <p className="mt-1 text-sm text-slate-500">
                    Calculate molar mass from a supported chemical formula.
                  </p>
                </div>
                <form onSubmit={calculate} className="space-y-5">
                  <div>
                    <label htmlFor="formula" className="mb-2 block text-sm font-medium text-slate-700">
                      Chemical formula
                    </label>
                    <input
                      id="formula"
                      name="formula"
                      type="text"
                      value={formula}
                      onChange={(event) => setFormula(event.target.value)}
                      maxLength={256}
                      required
                      placeholder="e.g. H2O"
                      autoComplete="off"
                      spellCheck={false}
                      className="w-full rounded-xl border border-slate-300 bg-white px-4 py-3 text-lg font-medium tracking-wide text-slate-900 outline-none transition placeholder:font-normal placeholder:text-slate-400 focus:border-teal-600 focus:ring-4 focus:ring-teal-100"
                    />
                    <p className="mt-2 text-xs text-slate-500">
                      Supports element subscripts, parentheses and hydrate notation (Â· or .).
                    </p>
                  </div>
                  <div>
                    <p className="mb-2 text-sm font-medium text-slate-700">Try an example</p>
                    <div className="flex flex-wrap gap-2">
                      {examples.map((example) => (
                        <button
                          key={example}
                          type="button"
                          onClick={() => {
                            setFormula(example);
                            clearResults();
                          }}
                          className="rounded-lg border border-slate-200 bg-slate-50 px-3 py-2 text-sm font-medium text-slate-700 transition hover:border-teal-300 hover:bg-teal-50 hover:text-teal-800"
                        >
                          {example}
                        </button>
                      ))}
                    </div>
                  </div>
                  <button
                    type="submit"
                    disabled={loading || !formula.trim()}
                    className="flex w-full items-center justify-center rounded-xl bg-slate-900 px-5 py-3.5 text-sm font-semibold text-white transition hover:bg-teal-800 disabled:cursor-not-allowed disabled:opacity-60"
                  >
                    {loading ? "Calculatingâ€¦" : "Calculate molar mass"}
                  </button>
                </form>
                <div className="mt-7 rounded-xl bg-slate-50 p-4">
                  <h3 className="text-sm font-semibold text-slate-800">Supported formula examples</h3>
                  <ul className="mt-2 space-y-1 text-sm leading-6 text-slate-600">
                    <li>Element symbols: H2O, NaCl, C6H12O6</li>
                    <li>Parentheses: Ca(OH)2, (NH4)2SO4</li>
                    <li>Hydrates: CuSO4Â·5H2O</li>
                  </ul>
                </div>
              </>
            ) : calculator === "moles" ? (
              <>
                <h2 className="text-xl font-semibold text-slate-950">Mole calculator</h2>
                <p className="mt-1 text-sm text-slate-500">
                  Select a conversion and provide the required quantities.
                </p>
                <div className="mt-5 grid grid-cols-1 gap-2 sm:grid-cols-2">
                  {(Object.keys(modeLabels) as MoleMode[]).map((item) => (
                    <button
                      key={item}
                      type="button"
                      onClick={() => changeMode(item)}
                      aria-pressed={mode === item}
                      className={`rounded-xl border px-4 py-3 text-left text-sm font-semibold transition ${mode === item ? "border-teal-700 bg-teal-50 text-teal-900" : "border-slate-200 text-slate-600 hover:border-teal-300"}`}
                    >
                      {modeLabels[item]}
                    </button>
                  ))}
                </div>
                <form onSubmit={calculate} className="mt-7 space-y-5">
                  <div>
                    <label htmlFor="quantity" className="mb-2 block text-sm font-medium text-slate-700">
                      {quantityLabel}
                    </label>
                    <input
                      id="quantity"
                      type="number"
                      inputMode="decimal"
                      min="0"
                      step={mode === "particles_to_moles" ? "1" : "any"}
                      required
                      value={quantity}
                      onChange={(event) => setQuantity(event.target.value)}
                      className="w-full rounded-xl border border-slate-300 px-4 py-3 text-slate-900 outline-none focus:border-teal-600 focus:ring-2 focus:ring-teal-100"
                    />
                  </div>
                  <div>
                    <label htmlFor="unit" className="mb-2 block text-sm font-medium text-slate-700">
                      Input unit
                    </label>
                    <select
                      id="unit"
                      value={unit}
                      onChange={(event) => setUnit(event.target.value)}
                      className="w-full rounded-xl border border-slate-300 bg-white px-4 py-3 text-slate-900 outline-none focus:border-teal-600 focus:ring-2 focus:ring-teal-100"
                    >
                      {unitOptions[mode].map((option) => (
                        <option key={option} value={option}>{option}</option>
                      ))}
                    </select>
                  </div>
                  {needsFormula && (
                    <div>
                      <label htmlFor="mole-formula" className="mb-2 block text-sm font-medium text-slate-700">
                        Chemical formula
                      </label>
                      <input
                        id="mole-formula"
                        type="text"
                        required
                        maxLength={256}
                        value={formula}
                        onChange={(event) => setFormula(event.target.value)}
                        placeholder="e.g. H2O"
                        autoComplete="off"
                        spellCheck={false}
                        className="w-full rounded-xl border border-slate-300 px-4 py-3 text-slate-900 outline-none focus:border-teal-600 focus:ring-2 focus:ring-teal-100"
                      />
                      <p className="mt-2 text-xs text-slate-500">
                        Examples: H2O, NaCl, Ca(OH)2, CuSO4Â·5H2O.
                      </p>
                    </div>
                  )}
                  <button
                    type="submit"
                    disabled={loading || !quantity.trim() || (needsFormula && !formula.trim())}
                    className="flex w-full items-center justify-center rounded-xl bg-slate-900 px-5 py-3.5 text-sm font-semibold text-white transition hover:bg-teal-800 disabled:cursor-not-allowed disabled:opacity-60"
                  >
                    {loading ? "Calculatingâ€¦" : "Calculate conversion"}
                  </button>
                </form>
                <div className="mt-7 rounded-xl bg-slate-50 p-4">
                  <h3 className="text-sm font-semibold text-slate-800">Equations used</h3>
                  <ul className="mt-2 space-y-1 text-sm leading-6 text-slate-600">
                    <li>Mass to moles: n = m / M</li>
                    <li>Moles to mass: m = n Ã— M</li>
                    <li>Particles to moles: n = N / Nâ‚</li>
                    <li>Moles to particles: N = n Ã— Nâ‚</li>
                  </ul>
                </div>
              </>
             ) : calculator === "limiting_reagent" || calculator === "excess_reagent" ? (
              <>
                <h2 className="text-xl font-semibold text-slate-950">{calculator === "limiting_reagent" ? "Limiting reagent calculator" : "Excess reagent calculator"}</h2>
                <p className="mt-1 text-sm text-slate-500">Use a balanced chemical equation and enter the initial amount of every reactant.</p>
                <form onSubmit={calculate} className="mt-7 space-y-5">
                  <div>
                    <label htmlFor="reagent-equation" className="mb-2 block text-sm font-medium text-slate-700">Balanced chemical equation</label>
                    <input id="reagent-equation" type="text" required maxLength={2048} value={reagentEquation}
                      onChange={(event) => { setReagentEquation(event.target.value); setReagentResult(null); setError(""); }}
                      placeholder="e.g. 2H2 + O2 -> 2H2O"
                      className="w-full rounded-xl border border-slate-300 px-4 py-3 text-slate-900 outline-none focus:border-teal-600 focus:ring-2 focus:ring-teal-100" />
                    <p className="mt-2 text-xs text-slate-500">Enter an already balanced equation. ChemVerse checks atom balance but does not balance it automatically.</p>
                  </div>
                  <div>
                    <label htmlFor="reactant-amounts" className="mb-2 block text-sm font-medium text-slate-700">Initial reactant quantities</label>
                    <textarea id="reactant-amounts" required rows={5} value={reagentAmountsText}
                      onChange={(event) => { setReagentAmountsText(event.target.value); setReagentResult(null); setError(""); }}
                      placeholder={"H2, 4, mol\nO2, 1, mol"}
                      className="w-full rounded-xl border border-slate-300 px-4 py-3 font-mono text-sm text-slate-900 outline-none focus:border-teal-600 focus:ring-2 focus:ring-teal-100" />
                    <p className="mt-2 text-xs leading-5 text-slate-500">One reactant per line: formula, quantity, unit. Supported units: mol, mmol, g, mg. Example: H2, 4, mol</p>
                  </div>
                  <button type="submit" disabled={loading || !reagentEquation.trim() || !reagentAmountsText.trim()}
                    className="flex w-full items-center justify-center rounded-xl bg-slate-900 px-5 py-3.5 text-sm font-semibold text-white transition hover:bg-teal-800 disabled:cursor-not-allowed disabled:opacity-60">
                    {loading ? "Calculating..." : calculator === "limiting_reagent" ? "Find limiting reagent" : "Calculate excess remaining"}
                  </button>
                </form>
                <div className="mt-7 rounded-xl bg-slate-50 p-4">
                  <h3 className="text-sm font-semibold text-slate-800">Method</h3>
                  <p className="mt-2 text-sm leading-6 text-slate-600">For each reactant, divide available moles by its balanced-equation coefficient. The smallest ratio determines the reaction extent and limiting reagent. The excess calculator then subtracts the amount consumed from each initial reactant amount.</p>
                </div>
              </>
             ) : calculator === "theoretical_yield" || calculator === "percentage_yield" ? (
              <>
                <h2 className="text-xl font-semibold text-slate-950">{calculator === "theoretical_yield" ? "Theoretical yield calculator" : "Percentage yield calculator"}</h2>
                <p className="mt-1 text-sm text-slate-500">Use a balanced equation, quantities of all reactants, and the product being evaluated.</p>
                <form onSubmit={calculate} className="mt-7 space-y-5">
                  <div><label htmlFor="yield-equation" className="mb-2 block text-sm font-medium text-slate-700">Balanced chemical equation</label>
                    <input id="yield-equation" required value={reagentEquation} onChange={(event) => { setReagentEquation(event.target.value); setYieldResult(null); setError(""); }} className="w-full rounded-xl border border-slate-300 px-4 py-3 text-slate-900 outline-none focus:border-teal-600 focus:ring-2 focus:ring-teal-100" />
                    <p className="mt-1 text-xs text-slate-500">The equation must already be balanced.</p></div>
                  <div><label htmlFor="yield-reactants" className="mb-2 block text-sm font-medium text-slate-700">Initial reactant quantities</label>
                    <textarea id="yield-reactants" required rows={4} value={reagentAmountsText} onChange={(event) => { setReagentAmountsText(event.target.value); setYieldResult(null); setError(""); }} className="w-full rounded-xl border border-slate-300 px-4 py-3 font-mono text-sm text-slate-900" />
                    <p className="mt-1 text-xs text-slate-500">One per line: formula, quantity, unit (mol, mmol, g, mg).</p></div>
                  <div><label htmlFor="yield-product" className="mb-2 block text-sm font-medium text-slate-700">Product formula</label>
                    <input id="yield-product" required value={yieldProductFormula} onChange={(event) => { setYieldProductFormula(event.target.value); setYieldResult(null); }} placeholder="e.g. H2O" className="w-full rounded-xl border border-slate-300 px-4 py-3 text-slate-900" /></div>
                  {calculator === "percentage_yield" && <div><label htmlFor="actual-yield" className="mb-2 block text-sm font-medium text-slate-700">Actual isolated product yield</label>
                    <div className="grid grid-cols-[minmax(0,1fr)_110px] gap-3"><input id="actual-yield" type="number" min="0" step="any" required value={actualYieldQuantity} onChange={(event) => setActualYieldQuantity(event.target.value)} className="w-full rounded-xl border border-slate-300 px-4 py-3 text-slate-900" />
                      <select value={actualYieldUnit} onChange={(event) => setActualYieldUnit(event.target.value)} aria-label="Actual yield unit" className="w-full rounded-xl border border-slate-300 bg-white px-3 py-3 text-slate-900">{["g","mg","mol","mmol"].map((u) => <option key={u}>{u}</option>)}</select></div></div>}
                  <button type="submit" disabled={loading || !reagentEquation.trim() || !reagentAmountsText.trim() || !yieldProductFormula.trim()} className="flex w-full items-center justify-center rounded-xl bg-slate-900 px-5 py-3.5 text-sm font-semibold text-white hover:bg-teal-800 disabled:opacity-60">{loading ? "Calculating..." : calculator === "theoretical_yield" ? "Calculate theoretical yield" : "Calculate percentage yield"}</button>
                </form>
                <div className="mt-7 rounded-xl bg-slate-50 p-4"><h3 className="text-sm font-semibold text-slate-800">Equations used</h3><p className="mt-2 text-sm text-slate-600">Theoretical yield is calculated from the limiting reactant and balanced product coefficient. Percentage yield = (actual yield / theoretical yield) × 100.</p></div>
              </>
             ) : calculator === "mass_to_mass" ? (
              <>
                <h2 className="text-xl font-semibold text-slate-950">Reactant and product mass calculator</h2>
                <p className="mt-1 text-sm text-slate-500">Use one known reactant mass to calculate the stoichiometrically required masses of all reactants and the theoretical masses of all products.</p>
                <form onSubmit={calculate} className="mt-7 space-y-5">
                  <div>
                    <label htmlFor="mass-to-mass-equation" className="mb-2 block text-sm font-medium text-slate-700">Balanced chemical equation</label>
                    <input id="mass-to-mass-equation" required maxLength={2048} value={massToMassEquation}
                      onChange={(event) => { setMassToMassEquation(event.target.value); setMassToMassResult(null); setError(""); }}
                      placeholder="e.g. CaCO3 -> CaO + CO2"
                      className="w-full rounded-xl border border-slate-300 px-4 py-3 text-slate-900" />
                    <p className="mt-1 text-xs text-slate-500">Enter an already balanced equation. ChemVerse verifies atom balance.</p>
                  </div>
                  <div>
                    <label htmlFor="mass-to-mass-basis" className="mb-2 block text-sm font-medium text-slate-700">Known reactant formula</label>
                    <input id="mass-to-mass-basis" required maxLength={256} value={massToMassBasisReactant}
                      onChange={(event) => { setMassToMassBasisReactant(event.target.value); setMassToMassResult(null); setError(""); }}
                      placeholder="e.g. CaCO3" className="w-full rounded-xl border border-slate-300 px-4 py-3 text-slate-900" />
                    <p className="mt-1 text-xs text-slate-500">Enter a formula exactly as it appears on the reactant side.</p>
                  </div>
                  <div>
                    <label htmlFor="mass-to-mass-input" className="mb-2 block text-sm font-medium text-slate-700">Known reactant mass</label>
                    <div className="grid grid-cols-[minmax(0,1fr)_110px] gap-3">
                      <input id="mass-to-mass-input" type="number" min="0" step="any" required value={massToMassInput}
                        onChange={(event) => { setMassToMassInput(event.target.value); setMassToMassResult(null); setError(""); }}
                        className="w-full rounded-xl border border-slate-300 px-4 py-3 text-slate-900" />
                      <select value={massToMassUnit} aria-label="Known reactant mass unit"
                        onChange={(event) => { setMassToMassUnit(event.target.value); setMassToMassResult(null); }}
                        className="w-full rounded-xl border border-slate-300 bg-white px-3 py-3 text-slate-900">
                        <option value="mg">mg</option><option value="g">g</option><option value="kg">kg</option>
                      </select>
                    </div>
                  </div>
                  <button type="submit" disabled={loading || !massToMassEquation.trim() || !massToMassBasisReactant.trim() || !massToMassInput.trim()}
                    className="flex w-full items-center justify-center rounded-xl bg-slate-900 px-5 py-3.5 text-sm font-semibold text-white hover:bg-teal-800 disabled:cursor-not-allowed disabled:opacity-60">
                    {loading ? "Calculating..." : "Calculate reactant and product masses"}
                  </button>
                </form>
                <div className="mt-7 rounded-xl bg-slate-50 p-4">
                  <h3 className="text-sm font-semibold text-slate-800">Stoichiometric method</h3>
                  <p className="mt-2 text-sm leading-6 text-slate-600">Convert the known reactant mass to moles, divide by its balanced coefficient to obtain reaction extent, then use each species coefficient and molar mass to calculate the corresponding masses.</p>
                  <p className="mt-2 text-xs leading-5 text-slate-500">This calculation assumes the other reactants are available in the exact stoichiometric amounts required; it does not determine a limiting reagent.</p>
                </div>
              </>
             ) : calculator === "balance_equation" ? (
              <>
                <h2 className="text-xl font-semibold text-slate-950">Chemical equation balancing</h2>
                <p className="mt-1 text-sm text-slate-500">Enter the correct reactant and product species. ChemVerse calculates the smallest whole-number coefficients.</p>
                <form onSubmit={calculate} className="mt-7 space-y-5">
                  <div><label htmlFor="unbalanced-equation" className="mb-2 block text-sm font-medium text-slate-700">Unbalanced chemical equation</label>
                    <input id="unbalanced-equation" required maxLength={2048} value={balanceEquationInput} onChange={(event) => { setBalanceEquationInput(event.target.value); setBalanceResult(null); setError(""); }} placeholder="e.g. Fe + O2 -> Fe2O3" className="w-full rounded-xl border border-slate-300 px-4 py-3 text-slate-900" />
                    <p className="mt-1 text-xs text-slate-500">Use + between species and → or -&gt; between reactants and products.</p></div>
                  <button type="submit" disabled={loading || !balanceEquationInput.trim()} className="flex w-full items-center justify-center rounded-xl bg-slate-900 px-5 py-3.5 text-sm font-semibold text-white hover:bg-teal-800 disabled:opacity-60">{loading ? "Balancing..." : "Balance equation"}</button>
                </form>
                <div className="mt-7 rounded-xl bg-slate-50 p-4"><h3 className="text-sm font-semibold text-slate-800">Method and scope</h3><p className="mt-2 text-sm leading-6 text-slate-600">An exact rational nullspace calculation finds integer coefficients while preserving every element. You must supply the correct products; this tool does not predict reaction products.</p></div>
              </>
             ) : calculator === "molarity" ? (
              <>
                <h2 className="text-xl font-semibold text-slate-950">Molarity calculator</h2>
                <p className="mt-1 text-sm text-slate-500">Calculate concentration from solute amount and final solution volume.</p>
                <div className="mt-5 grid grid-cols-2 gap-2">
                  <button type="button" onClick={() => { setMolarityBasis("amount"); setMolarityUnit("mol"); setMolarityResult(null); setError(""); }} aria-pressed={molarityBasis === "amount"}
                    className={"rounded-xl border px-4 py-3 text-sm font-semibold " + (molarityBasis === "amount" ? "border-teal-700 bg-teal-50 text-teal-900" : "border-slate-200 text-slate-600")}>Amount of substance</button>
                  <button type="button" onClick={() => { setMolarityBasis("mass"); setMolarityUnit("g"); setMolarityResult(null); setError(""); }} aria-pressed={molarityBasis === "mass"}
                    className={"rounded-xl border px-4 py-3 text-sm font-semibold " + (molarityBasis === "mass" ? "border-teal-700 bg-teal-50 text-teal-900" : "border-slate-200 text-slate-600")}>Solute mass</button>
                </div>
                <form onSubmit={calculate} className="mt-7 space-y-5">
                  <div>
                    <label htmlFor="molarity-quantity" className="mb-2 block text-sm font-medium text-slate-700">{molarityBasis === "amount" ? "Amount of solute" : "Mass of solute"}</label>
                    <div className="grid grid-cols-[minmax(0,1fr)_110px] gap-3">
                      <input id="molarity-quantity" type="number" min="0" step="any" required value={molarityQuantity} onChange={(event) => setMolarityQuantity(event.target.value)}
                        className="w-full rounded-xl border border-slate-300 px-4 py-3 text-slate-900 outline-none focus:border-teal-600 focus:ring-2 focus:ring-teal-100" />
                      <select value={molarityUnit} onChange={(event) => setMolarityUnit(event.target.value)} aria-label="Solute quantity unit" className="w-full rounded-xl border border-slate-300 bg-white px-3 py-3 text-slate-900">
                        {(molarityBasis === "amount" ? ["mol", "mmol", "umol"] : ["g", "mg", "kg"]).map((item) => <option key={item} value={item}>{item}</option>)}
                      </select>
                    </div>
                  </div>
                  {molarityBasis === "mass" && <div>
                    <label htmlFor="molarity-formula" className="mb-2 block text-sm font-medium text-slate-700">Solute chemical formula</label>
                    <input id="molarity-formula" type="text" required maxLength={256} value={formula} onChange={(event) => setFormula(event.target.value)} placeholder="e.g. NaCl" autoComplete="off" spellCheck={false}
                      className="w-full rounded-xl border border-slate-300 px-4 py-3 text-slate-900 outline-none focus:border-teal-600 focus:ring-2 focus:ring-teal-100" />
                    <p className="mt-2 text-xs text-slate-500">Formula is used to calculate the solute molar mass.</p>
                  </div>}
                  <div>
                    <label htmlFor="solution-volume" className="mb-2 block text-sm font-medium text-slate-700">Final solution volume</label>
                    <div className="grid grid-cols-[minmax(0,1fr)_110px] gap-3">
                      <input id="solution-volume" type="number" min="0" step="any" required value={solutionVolume} onChange={(event) => setSolutionVolume(event.target.value)}
                        className="w-full rounded-xl border border-slate-300 px-4 py-3 text-slate-900 outline-none focus:border-teal-600 focus:ring-2 focus:ring-teal-100" />
                      <select value={volumeUnit} onChange={(event) => setVolumeUnit(event.target.value)} aria-label="Solution volume unit" className="w-full rounded-xl border border-slate-300 bg-white px-3 py-3 text-slate-900">
                        <option value="L">L</option><option value="mL">mL</option>
                      </select>
                    </div>
                  </div>
                  <button type="submit" disabled={loading || !molarityQuantity.trim() || !solutionVolume.trim() || (molarityBasis === "mass" && !formula.trim())}
                    className="flex w-full items-center justify-center rounded-xl bg-slate-900 px-5 py-3.5 text-sm font-semibold text-white transition hover:bg-teal-800 disabled:cursor-not-allowed disabled:opacity-60">{loading ? "Calculating?" : "Calculate molarity"}</button>
                </form>
                <div className="mt-7 rounded-xl bg-slate-50 p-4">
                  <h3 className="text-sm font-semibold text-slate-800">Equation used</h3>
                  <p className="mt-2 text-sm leading-6 text-slate-600">Molarity: c = n / V, where n is amount of solute in moles and V is final solution volume in litres.</p>
                  <p className="mt-2 text-xs leading-5 text-slate-500">Use the final solution volume after dissolving and making up to volume.</p>
                </div>
              </>
            ) : calculator === "molality" ? (
              <>
                <h2 className="text-xl font-semibold text-slate-950">Molality calculator</h2>
                <p className="mt-1 text-sm text-slate-500">Calculate the amount of solute per kilogram of solvent.</p>
                <div className="mt-5 grid grid-cols-2 gap-2">
                  <button type="button" onClick={() => { setMolalityBasis("amount"); setMolalityUnit("mol"); setMolalityResult(null); setError(""); }}
                    aria-pressed={molalityBasis === "amount"}
                    className={"rounded-xl border px-4 py-3 text-sm font-semibold " + (molalityBasis === "amount" ? "border-teal-700 bg-teal-50 text-teal-900" : "border-slate-200 text-slate-600")}>Amount of substance</button>
                  <button type="button" onClick={() => { setMolalityBasis("mass"); setMolalityUnit("g"); setMolalityResult(null); setError(""); }}
                    aria-pressed={molalityBasis === "mass"}
                    className={"rounded-xl border px-4 py-3 text-sm font-semibold " + (molalityBasis === "mass" ? "border-teal-700 bg-teal-50 text-teal-900" : "border-slate-200 text-slate-600")}>Solute mass</button>
                </div>
                <form onSubmit={calculate} className="mt-7 space-y-5">
                  <div>
                    <label htmlFor="molality-quantity" className="mb-2 block text-sm font-medium text-slate-700">{molalityBasis === "amount" ? "Amount of solute" : "Mass of solute"}</label>
                    <div className="grid grid-cols-[minmax(0,1fr)_110px] gap-3">
                      <input id="molality-quantity" type="number" min="0" step="any" required value={molalityQuantity}
                        onChange={(event) => setMolalityQuantity(event.target.value)}
                        className="w-full rounded-xl border border-slate-300 px-4 py-3 text-slate-900 outline-none focus:border-teal-600 focus:ring-2 focus:ring-teal-100" />
                      <select value={molalityUnit} onChange={(event) => setMolalityUnit(event.target.value)} aria-label="Solute quantity unit"
                        className="w-full rounded-xl border border-slate-300 bg-white px-3 py-3 text-slate-900">
                        {(molalityBasis === "amount" ? ["mol", "mmol", "umol"] : ["g", "mg", "kg"]).map((item) => <option key={item} value={item}>{item}</option>)}
                      </select>
                    </div>
                  </div>
                  {molalityBasis === "mass" && <div>
                    <label htmlFor="molality-formula" className="mb-2 block text-sm font-medium text-slate-700">Solute chemical formula</label>
                    <input id="molality-formula" type="text" required maxLength={256} value={formula}
                      onChange={(event) => setFormula(event.target.value)} placeholder="e.g. NaCl" autoComplete="off" spellCheck={false}
                      className="w-full rounded-xl border border-slate-300 px-4 py-3 text-slate-900 outline-none focus:border-teal-600 focus:ring-2 focus:ring-teal-100" />
                    <p className="mt-2 text-xs text-slate-500">The formula is used to calculate the solute molar mass.</p>
                  </div>}
                  <div>
                    <label htmlFor="solvent-mass" className="mb-2 block text-sm font-medium text-slate-700">Mass of solvent (not solution)</label>
                    <div className="grid grid-cols-[minmax(0,1fr)_110px] gap-3">
                      <input id="solvent-mass" type="number" min="0" step="any" required value={solventMass}
                        onChange={(event) => setSolventMass(event.target.value)}
                        className="w-full rounded-xl border border-slate-300 px-4 py-3 text-slate-900 outline-none focus:border-teal-600 focus:ring-2 focus:ring-teal-100" />
                      <select value={solventMassUnit} onChange={(event) => setSolventMassUnit(event.target.value)} aria-label="Solvent mass unit"
                        className="w-full rounded-xl border border-slate-300 bg-white px-3 py-3 text-slate-900">
                        <option value="kg">kg</option><option value="g">g</option><option value="mg">mg</option>
                      </select>
                    </div>
                  </div>
                  <button type="submit" disabled={loading || !molalityQuantity.trim() || !solventMass.trim() || (molalityBasis === "mass" && !formula.trim())}
                    className="flex w-full items-center justify-center rounded-xl bg-slate-900 px-5 py-3.5 text-sm font-semibold text-white transition hover:bg-teal-800 disabled:cursor-not-allowed disabled:opacity-60">
                    {loading ? "Calculating?" : "Calculate molality"}
                  </button>
                </form>
                <div className="mt-7 rounded-xl bg-slate-50 p-4">
                  <h3 className="text-sm font-semibold text-slate-800">Equation used</h3>
                  <p className="mt-2 text-sm leading-6 text-slate-600">Molality: m = n(solute) / mass(solvent in kg).</p>
                  <p className="mt-2 text-xs leading-5 text-slate-500">Use the mass of solvent alone. Do not enter the total mass of the solution.</p>
                </div>
              </>
            ) : calculator === "normality" ? (
              <>
                <h2 className="text-xl font-semibold text-slate-950">Normality calculator</h2>
                <p className="mt-1 text-sm text-slate-500">Calculate equivalents per litre using a manually entered n-factor.</p>
                <div className="mt-5 grid grid-cols-2 gap-2">
                  <button type="button" onClick={() => { setNormalityBasis("amount"); setNormalityUnit("mol"); setNormalityResult(null); setError(""); }}
                    aria-pressed={normalityBasis === "amount"}
                    className={"rounded-xl border px-4 py-3 text-sm font-semibold " + (normalityBasis === "amount" ? "border-teal-700 bg-teal-50 text-teal-900" : "border-slate-200 text-slate-600")}>Amount of substance</button>
                  <button type="button" onClick={() => { setNormalityBasis("mass"); setNormalityUnit("g"); setNormalityResult(null); setError(""); }}
                    aria-pressed={normalityBasis === "mass"}
                    className={"rounded-xl border px-4 py-3 text-sm font-semibold " + (normalityBasis === "mass" ? "border-teal-700 bg-teal-50 text-teal-900" : "border-slate-200 text-slate-600")}>Solute mass</button>
                </div>
                <form onSubmit={calculate} className="mt-7 space-y-5">
                  <div>
                    <label htmlFor="normality-quantity" className="mb-2 block text-sm font-medium text-slate-700">{normalityBasis === "amount" ? "Amount of solute" : "Mass of solute"}</label>
                    <div className="grid grid-cols-[minmax(0,1fr)_110px] gap-3">
                      <input id="normality-quantity" type="number" min="0" step="any" required value={normalityQuantity}
                        onChange={(event) => setNormalityQuantity(event.target.value)}
                        className="w-full rounded-xl border border-slate-300 px-4 py-3 text-slate-900" />
                      <select value={normalityUnit} onChange={(event) => setNormalityUnit(event.target.value)} aria-label="Solute quantity unit"
                        className="w-full rounded-xl border border-slate-300 bg-white px-3 py-3 text-slate-900">
                        {(normalityBasis === "amount" ? ["mol", "mmol", "umol"] : ["g", "mg", "kg"]).map((item) => <option key={item} value={item}>{item}</option>)}
                      </select>
                    </div>
                  </div>
                  {normalityBasis === "mass" && <div>
                    <label htmlFor="normality-formula" className="mb-2 block text-sm font-medium text-slate-700">Solute chemical formula</label>
                    <input id="normality-formula" type="text" required maxLength={256} value={formula}
                      onChange={(event) => setFormula(event.target.value)} placeholder="e.g. H2SO4" autoComplete="off" spellCheck={false}
                      className="w-full rounded-xl border border-slate-300 px-4 py-3 text-slate-900" />
                  </div>}
                  <div>
                    <label htmlFor="normality-factor" className="mb-2 block text-sm font-medium text-slate-700">Reaction n-factor</label>
                    <input id="normality-factor" type="number" min="0" step="any" required value={normalityFactor}
                      onChange={(event) => setNormalityFactor(event.target.value)}
                      className="w-full rounded-xl border border-slate-300 px-4 py-3 text-slate-900" />
                    <p className="mt-2 text-xs leading-5 text-slate-500">Enter the equivalence factor for the specific balanced reaction. It may vary with reaction context.</p>
                  </div>
                  <div>
                    <label htmlFor="normality-volume" className="mb-2 block text-sm font-medium text-slate-700">Final solution volume</label>
                    <div className="grid grid-cols-[minmax(0,1fr)_110px] gap-3">
                      <input id="normality-volume" type="number" min="0" step="any" required value={normalityVolume}
                        onChange={(event) => setNormalityVolume(event.target.value)}
                        className="w-full rounded-xl border border-slate-300 px-4 py-3 text-slate-900" />
                      <select value={normalityVolumeUnit} onChange={(event) => setNormalityVolumeUnit(event.target.value)} aria-label="Solution volume unit"
                        className="w-full rounded-xl border border-slate-300 bg-white px-3 py-3 text-slate-900">
                        <option value="L">L</option><option value="mL">mL</option>
                      </select>
                    </div>
                  </div>
                  <button type="submit" disabled={loading || !normalityQuantity.trim() || !normalityFactor.trim() || !normalityVolume.trim() || (normalityBasis === "mass" && !formula.trim())}
                    className="flex w-full items-center justify-center rounded-xl bg-slate-900 px-5 py-3.5 text-sm font-semibold text-white transition hover:bg-teal-800 disabled:cursor-not-allowed disabled:opacity-60">
                    {loading ? "Calculatingâ€¦" : "Calculate normality"}
                  </button>
                </form>
                <div className="mt-7 rounded-xl bg-slate-50 p-4">
                  <h3 className="text-sm font-semibold text-slate-800">Equation used</h3>
                  <p className="mt-2 text-sm text-slate-700">N = (n Ã— n-factor) / V = M Ã— n-factor</p>
                  <p className="mt-2 text-xs leading-5 text-slate-500">V is final solution volume in litres. The calculator does not infer or validate the reaction n-factor.</p>
                </div>
              </>
            ) : calculator === "ppm_ppb" ? (
              <>
                <h2 className="text-xl font-semibold text-slate-950">PPM and PPB calculator</h2>
                <p className="mt-1 text-sm text-slate-500">Choose the concentration basis. Mass fraction reports ppm and ppb; mass/volume reports mg/L and Âµg/L.</p>
                <div className="mt-5">
                  <label htmlFor="ppm-basis" className="mb-2 block text-sm font-medium text-slate-700">Concentration basis</label>
                  <select id="ppm-basis" value={ppmBasis}
                    onChange={(event) => {
                      const next = event.target.value as "mass_fraction" | "mass_volume";
                      setPpmBasis(next);
                      setPpmSampleUnit(next === "mass_fraction" ? "kg" : "L");
                      setPpmPpbResult(null); setError("");
                    }}
                    className="w-full rounded-xl border border-slate-300 bg-white px-4 py-3 text-slate-900">
                    <option value="mass_fraction">Mass fraction (mass / mass)</option>
                    <option value="mass_volume">Mass concentration (mass / volume)</option>
                  </select>
                </div>
                <form onSubmit={calculate} className="mt-6 space-y-5">
                  <div>
                    <label htmlFor="ppm-solute-mass" className="mb-2 block text-sm font-medium text-slate-700">Mass of solute</label>
                    <div className="grid grid-cols-[minmax(0,1fr)_110px] gap-3">
                      <input id="ppm-solute-mass" type="number" min="0" step="any" required value={ppmSoluteMass}
                        onChange={(event) => setPpmSoluteMass(event.target.value)}
                        className="w-full rounded-xl border border-slate-300 px-4 py-3 text-slate-900" />
                      <select value={ppmSoluteUnit} aria-label="Solute mass unit"
                        onChange={(event) => setPpmSoluteUnit(event.target.value)}
                        className="w-full rounded-xl border border-slate-300 bg-white px-3 py-3 text-slate-900">
                        <option value="ng">ng</option><option value="ug">Âµg</option><option value="mg">mg</option><option value="g">g</option>
                      </select>
                    </div>
                  </div>
                  <div>
                    <label htmlFor="ppm-sample-quantity" className="mb-2 block text-sm font-medium text-slate-700">{ppmBasis === "mass_fraction" ? "Total sample mass" : "Final total sample volume"}</label>
                    <div className="grid grid-cols-[minmax(0,1fr)_110px] gap-3">
                      <input id="ppm-sample-quantity" type="number" min="0" step="any" required value={ppmSampleQuantity}
                        onChange={(event) => setPpmSampleQuantity(event.target.value)}
                        className="w-full rounded-xl border border-slate-300 px-4 py-3 text-slate-900" />
                      <select value={ppmSampleUnit} aria-label="Sample quantity unit"
                        onChange={(event) => setPpmSampleUnit(event.target.value)}
                        className="w-full rounded-xl border border-slate-300 bg-white px-3 py-3 text-slate-900">
                        {ppmBasis === "mass_fraction" ? <><option value="kg">kg</option><option value="g">g</option><option value="mg">mg</option></> : <><option value="L">L</option><option value="mL">mL</option></>}
                      </select>
                    </div>
                  </div>
                  <button type="submit" disabled={loading || !ppmSoluteMass.trim() || !ppmSampleQuantity.trim()}
                    className="flex w-full items-center justify-center rounded-xl bg-slate-900 px-5 py-3.5 text-sm font-semibold text-white transition hover:bg-teal-800 disabled:cursor-not-allowed disabled:opacity-60">
                    {loading ? "Calculatingâ€¦" : "Calculate concentration"}
                  </button>
                </form>
                <div className="mt-7 rounded-xl bg-slate-50 p-4">
                  <h3 className="text-sm font-semibold text-slate-800">Equation and basis</h3>
                  <p className="mt-2 text-sm text-slate-700">{ppmBasis === "mass_fraction" ? "ppm = (mass of solute / total sample mass) Ã— 10â¶; ppb = mass fraction Ã— 10â¹." : "Mass concentration = mass of solute / final sample volume. Results are reported as mg/L and Âµg/L."}</p>
                  <p className="mt-2 text-xs leading-5 text-slate-500">{ppmBasis === "mass_fraction" ? "For mass fraction, 1 ppm = 1 mg/kg and 1 ppb = 1 Âµg/kg." : "mg/L and Âµg/L are not automatically labelled ppm or ppb. A density value is required to convert mass/volume to mass fraction."}</p>
                </div>
              </>
            ) : calculator === "mole_fraction" ? (
              <>
                <h2 className="text-xl font-semibold text-slate-950">Mole fraction calculator</h2>
                <p className="mt-1 text-sm text-slate-500">Enter the amount of every component in the same mixture. Add at least two components.</p>
                <form onSubmit={calculate} className="mt-6 space-y-4">
                  {moleFractionComponents.map((item, index) => (
                    <div key={index} className="rounded-xl border border-slate-200 p-4">
                      <div className="mb-3 flex items-center justify-between gap-2">
                        <span className="text-sm font-semibold text-slate-800">Component {index + 1}</span>
                        {moleFractionComponents.length > 2 && (
                          <button type="button" onClick={() => { setMoleFractionComponents((current) => current.filter((_, i) => i !== index)); setMoleFractionResult(null); setError(""); }}
                            className="text-xs font-semibold text-rose-700 hover:text-rose-900">Remove</button>
                        )}
                      </div>
                      <label htmlFor={"mf-name-" + index} className="mb-1 block text-xs font-medium text-slate-600">Component name</label>
                      <input id={"mf-name-" + index} required maxLength={80} value={item.name}
                        onChange={(event) => { const value = event.target.value; setMoleFractionComponents((current) => current.map((entry, i) => i === index ? { ...entry, name: value } : entry)); setMoleFractionResult(null); }}
                        placeholder="e.g. Water" className="mb-3 w-full rounded-xl border border-slate-300 px-3 py-2.5 text-slate-900" />
                      <label htmlFor={"mf-amount-" + index} className="mb-1 block text-xs font-medium text-slate-600">Amount of substance</label>
                      <div className="grid grid-cols-[minmax(0,1fr)_110px] gap-3">
                        <input id={"mf-amount-" + index} type="number" min="0" step="any" required value={item.amount}
                          onChange={(event) => { const value = event.target.value; setMoleFractionComponents((current) => current.map((entry, i) => i === index ? { ...entry, amount: value } : entry)); setMoleFractionResult(null); }}
                          className="w-full rounded-xl border border-slate-300 px-3 py-2.5 text-slate-900" />
                        <select value={item.unit} aria-label={"Amount unit for component " + (index + 1)}
                          onChange={(event) => { const value = event.target.value; setMoleFractionComponents((current) => current.map((entry, i) => i === index ? { ...entry, unit: value } : entry)); setMoleFractionResult(null); }}
                          className="w-full rounded-xl border border-slate-300 bg-white px-3 py-2.5 text-slate-900">
                          <option value="mol">mol</option><option value="mmol">mmol</option><option value="umol">Âµmol</option>
                        </select>
                      </div>
                    </div>
                  ))}
                  <button type="button" disabled={moleFractionComponents.length >= 10}
                    onClick={() => { setMoleFractionComponents((current) => [...current, { name: "Component " + String.fromCharCode(65 + current.length), amount: "1", unit: "mol" }]); setMoleFractionResult(null); }}
                    className="w-full rounded-xl border border-dashed border-teal-400 px-4 py-3 text-sm font-semibold text-teal-800 hover:bg-teal-50 disabled:opacity-50">+ Add component (up to 10 in the interface)</button>
                  <button type="submit" disabled={loading || moleFractionComponents.length < 2 || moleFractionComponents.some((item) => !item.name.trim() || !item.amount.trim())}
                    className="flex w-full items-center justify-center rounded-xl bg-slate-900 px-5 py-3.5 text-sm font-semibold text-white transition hover:bg-teal-800 disabled:cursor-not-allowed disabled:opacity-60">
                    {loading ? "Calculatingâ€¦" : "Calculate mole fractions"}
                  </button>
                </form>
                <div className="mt-7 rounded-xl bg-slate-50 p-4">
                  <h3 className="text-sm font-semibold text-slate-800">Equation used</h3>
                  <p className="mt-2 text-sm text-slate-700">xáµ¢ = náµ¢ / Î£nâ±¼</p>
                  <p className="mt-2 text-xs leading-5 text-slate-500">Enter all components in the mixture. Mole fractions are dimensionless and their sum is 1.</p>
                </div>
              </>
            ) : calculator === "percentage_concentration" ? (
              <>
                <h2 className="text-xl font-semibold text-slate-950">Percentage concentration</h2>
                <p className="mt-1 text-sm text-slate-500">Choose the concentration basis and enter the solute quantity and total solution quantity.</p>
                <div className="mt-5">
                  <label htmlFor="percentage-type" className="mb-2 block text-sm font-medium text-slate-700">Concentration type</label>
                  <select id="percentage-type" value={percentageType}
                    onChange={(event) => {
                      const next = event.target.value as "w_w" | "w_v" | "v_v";
                      setPercentageType(next);
                      setPercentageSoluteUnit(next === "v_v" ? "mL" : "g");
                      setPercentageSolutionUnit(next === "w_w" ? "g" : "mL");
                      setPercentageResult(null); setError("");
                    }}
                    className="w-full rounded-xl border border-slate-300 bg-white px-4 py-3 text-slate-900">
                    <option value="w_w">% w/w â€” mass / mass</option>
                    <option value="w_v">% w/v â€” mass / volume</option>
                    <option value="v_v">% v/v â€” volume / volume</option>
                  </select>
                </div>
                <form onSubmit={calculate} className="mt-6 space-y-5">
                  <div>
                    <label htmlFor="percentage-solute" className="mb-2 block text-sm font-medium text-slate-700">{percentageType === "v_v" ? "Volume of solute" : "Mass of solute"}</label>
                    <div className="grid grid-cols-[minmax(0,1fr)_110px] gap-3">
                      <input id="percentage-solute" type="number" min="0" step="any" required value={percentageSolute}
                        onChange={(event) => setPercentageSolute(event.target.value)}
                        className="w-full rounded-xl border border-slate-300 px-4 py-3 text-slate-900" />
                      <select value={percentageSoluteUnit} aria-label="Solute quantity unit"
                        onChange={(event) => setPercentageSoluteUnit(event.target.value)}
                        className="w-full rounded-xl border border-slate-300 bg-white px-3 py-3 text-slate-900">
                        {(percentageType === "v_v" ? ["uL", "mL", "L"] : ["mg", "g", "kg"]).map((item) => <option key={item} value={item}>{item === "uL" ? "ÂµL" : item}</option>)}
                      </select>
                    </div>
                  </div>
                  <div>
                    <label htmlFor="percentage-solution" className="mb-2 block text-sm font-medium text-slate-700">{percentageType === "w_w" ? "Total mass of solution" : "Final total volume of solution"}</label>
                    <div className="grid grid-cols-[minmax(0,1fr)_110px] gap-3">
                      <input id="percentage-solution" type="number" min="0" step="any" required value={percentageSolution}
                        onChange={(event) => setPercentageSolution(event.target.value)}
                        className="w-full rounded-xl border border-slate-300 px-4 py-3 text-slate-900" />
                      <select value={percentageSolutionUnit} aria-label="Total solution quantity unit"
                        onChange={(event) => setPercentageSolutionUnit(event.target.value)}
                        className="w-full rounded-xl border border-slate-300 bg-white px-3 py-3 text-slate-900">
                        {(percentageType === "w_w" ? ["mg", "g", "kg"] : ["mL", "L"]).map((item) => <option key={item} value={item}>{item}</option>)}
                      </select>
                    </div>
                  </div>
                  <button type="submit" disabled={loading || !percentageSolute.trim() || !percentageSolution.trim()}
                    className="flex w-full items-center justify-center rounded-xl bg-slate-900 px-5 py-3.5 text-sm font-semibold text-white transition hover:bg-teal-800 disabled:cursor-not-allowed disabled:opacity-60">
                    {loading ? "Calculatingâ€¦" : "Calculate percentage"}
                  </button>
                </form>
                <div className="mt-7 rounded-xl bg-slate-50 p-4">
                  <h3 className="text-sm font-semibold text-slate-800">Equation used</h3>
                  <p className="mt-2 text-sm text-slate-700">{percentageType === "w_w" ? "% w/w = (mass of solute / mass of solution) Ã— 100" : percentageType === "w_v" ? "% w/v = (mass of solute in g / final solution volume in mL) Ã— 100" : "% v/v = (volume of solute / final solution volume) Ã— 100"}</p>
                  <p className="mt-2 text-xs leading-5 text-slate-500">Use total solution mass or final total solution volume, as appropriateâ€”not the amount of solvent added.</p>
                </div>
              </>
            ) : (
              <>
                <h2 className="text-xl font-semibold text-slate-950">Dilution calculator</h2>
                <p className="mt-1 text-sm text-slate-500">Enter three known quantities and choose the one to calculate.</p>
                <div className="mt-5">
                  <label htmlFor="dilution-solve-for" className="mb-2 block text-sm font-medium text-slate-700">Calculate unknown</label>
                  <select id="dilution-solve-for" value={dilutionSolveFor}
                    onChange={(event) => { setDilutionSolveFor(event.target.value as "c1" | "v1" | "c2" | "v2"); setDilutionResult(null); setError(""); }}
                    className="w-full rounded-xl border border-slate-300 bg-white px-4 py-3 text-slate-900">
                    <option value="c1">Initial concentration (C1)</option>
                    <option value="v1">Initial aliquot volume (V1)</option>
                    <option value="c2">Final concentration (C2)</option>
                    <option value="v2">Final solution volume (V2)</option>
                  </select>
                </div>
                <div className="mt-5 grid grid-cols-2 gap-3">
                  <div>
                    <label htmlFor="dilution-concentration-unit" className="mb-2 block text-sm font-medium text-slate-700">Concentration unit</label>
                    <select id="dilution-concentration-unit" value={dilutionConcentrationUnit}
                      onChange={(event) => { setDilutionConcentrationUnit(event.target.value); setDilutionResult(null); }}
                      className="w-full rounded-xl border border-slate-300 bg-white px-3 py-3 text-slate-900">
                      <option value="M">M</option><option value="mM">mM</option><option value="uM">ÂµM</option><option value="nM">nM</option>
                    </select>
                  </div>
                  <div>
                    <label htmlFor="dilution-volume-unit" className="mb-2 block text-sm font-medium text-slate-700">Volume unit</label>
                    <select id="dilution-volume-unit" value={dilutionVolumeUnit}
                      onChange={(event) => { setDilutionVolumeUnit(event.target.value); setDilutionResult(null); }}
                      className="w-full rounded-xl border border-slate-300 bg-white px-3 py-3 text-slate-900">
                      <option value="L">L</option><option value="mL">mL</option><option value="uL">ÂµL</option>
                    </select>
                  </div>
                </div>
                <form onSubmit={calculate} className="mt-6 space-y-4">
                  {([
                    ["c1", "Initial concentration (C1)", dilutionConcentrationUnit],
                    ["v1", "Initial aliquot volume (V1)", dilutionVolumeUnit],
                    ["c2", "Final concentration (C2)", dilutionConcentrationUnit],
                    ["v2", "Final solution volume (V2)", dilutionVolumeUnit],
                  ] as const).map(([key, label, unitLabel]) => (
                    <div key={key}>
                      <label htmlFor={"dilution-" + key} className="mb-2 flex items-center justify-between gap-2 text-sm font-medium text-slate-700">
                        <span>{label}</span><span className="text-xs text-slate-500">{unitLabel}</span>
                      </label>
                      <div className="relative">
                        <input id={"dilution-" + key} type="number" min="0" step="any"
                          required={dilutionSolveFor !== key} disabled={dilutionSolveFor === key}
                          value={dilutionSolveFor === key ? "" : dilutionValues[key]}
                          onChange={(event) => { setDilutionValues((current) => ({ ...current, [key]: event.target.value })); setDilutionResult(null); }}
                          placeholder={dilutionSolveFor === key ? "Calculated value" : "Enter value"}
                          className="w-full rounded-xl border border-slate-300 px-4 py-3 text-slate-900 outline-none focus:border-teal-600 focus:ring-2 focus:ring-teal-100 disabled:cursor-not-allowed disabled:bg-slate-100 disabled:text-slate-400" />
                        {dilutionSolveFor === key && <span className="absolute right-3 top-1/2 -translate-y-1/2 rounded-md bg-teal-50 px-2 py-1 text-xs font-semibold text-teal-800">Unknown</span>}
                      </div>
                    </div>
                  ))}
                  <button type="submit" disabled={loading || (Object.entries(dilutionValues).some(([key, value]) => key !== dilutionSolveFor && !value.trim()))}
                    className="flex w-full items-center justify-center rounded-xl bg-slate-900 px-5 py-3.5 text-sm font-semibold text-white transition hover:bg-teal-800 disabled:cursor-not-allowed disabled:opacity-60">
                    {loading ? "Calculatingâ€¦" : "Calculate dilution"}
                  </button>
                </form>
                <div className="mt-7 rounded-xl bg-slate-50 p-4">
                  <h3 className="text-sm font-semibold text-slate-800">Dilution equation</h3>
                  <p className="mt-2 text-sm text-slate-700">C1 Ã— V1 = C2 Ã— V2</p>
                  <p className="mt-2 text-xs leading-5 text-slate-500">Use the same concentration unit for C1 and C2, and the same volume unit for V1 and V2. V2 is the final total solution volume.</p>
                </div>
              </>
            )}

            {error && (
              <div role="alert" className="mt-5 rounded-xl border border-rose-200 bg-rose-50 p-4 text-sm text-rose-800">
                {error}
              </div>
            )}
          </section>

          <section className="space-y-5" aria-live="polite">
            {!molecularResult && !moleResult && !reagentResult && !yieldResult && !balanceResult && !molarityResult && !molalityResult && !dilutionResult && !normalityResult && !percentageResult && !moleFractionResult && !ppmPpbResult && !massConcentrationResult && !solutionPreparationResult && !acidBaseResult && !ionConcentrationResult && !advancedAcidBaseResult && !bufferResult && !error && (
              <div className="flex min-h-[340px] flex-col items-center justify-center rounded-2xl border border-dashed border-slate-300 bg-white px-8 py-12 text-center">
                <div className="mb-4 flex h-14 w-14 items-center justify-center rounded-2xl bg-teal-50 text-2xl text-teal-700">
                  {calculator === "molecular_weight" ? "M" : calculator === "moles" ? "n" : calculator === "molarity" ? "c" : calculator === "molality" ? "m" : calculator === "normality" ? "N" : calculator === "percentage_concentration" ? "%" : calculator === "mole_fraction" ? "x" : calculator === "ppm_ppb" ? "ppm" : calculator === "mass_concentration" ? "m/V" : calculator === "solution_preparation" ? "Prep" : "C"}
                </div>
                <h2 className="text-lg font-semibold text-slate-900">Your result will appear here</h2>
                <p className="mt-2 max-w-sm text-sm leading-6 text-slate-500">
                  Enter the required values and calculate to see your result, units, and working.
                </p>
              </div>
            )}

            {advancedAcidBaseResult && (
              <>
                <div className="rounded-2xl bg-slate-900 p-7 text-white shadow-sm">
                  <p className="text-sm font-medium text-teal-200">Calculated {advancedAcidBaseResult.calculated_label}</p>
                  <div className="mt-3 break-all text-4xl font-bold tracking-tight sm:text-5xl">{advancedAcidBaseResult.calculated_value.toFixed(6)}</div>
                  <p className="mt-3 text-sm text-slate-300">Ion concentration: {formatMoleValue(advancedAcidBaseResult.ion_concentration_mol_l, "mol/L")} mol/L</p>
                  {advancedAcidBaseResult.dissociation_fraction != null && <p className="mt-2 text-sm text-slate-300">Dissociation fraction: {(advancedAcidBaseResult.dissociation_fraction * 100).toPrecision(5)}%</p>}
                  {advancedAcidBaseResult.undissociated_concentration_mol_l != null && <p className="mt-1 text-sm text-slate-300">Undissociated species: {formatMoleValue(advancedAcidBaseResult.undissociated_concentration_mol_l, "mol/L")} mol/L</p>}
                </div>
                <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm"><h2 className="text-lg font-semibold text-slate-950">Calculation steps</h2><ol className="mt-4 space-y-3">{advancedAcidBaseResult.calculation_steps.map((step,index)=><li key={index} className="flex gap-3 text-sm leading-6 text-slate-700"><span className="flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-teal-50 text-xs font-semibold text-teal-800">{index+1}</span><span>{step}</span></li>)}</ol></div>
                <div className="rounded-xl border border-amber-200 bg-amber-50 p-5"><h3 className="text-sm font-semibold text-amber-950">Scientific notes and limitations</h3><ul className="mt-2 list-disc space-y-1 pl-5 text-sm leading-6 text-amber-900">{advancedAcidBaseResult.notes.map((note,index)=><li key={index}>{note}</li>)}</ul></div>
              </>
            )}

            {bufferResult && (
              <>
                <div className="rounded-2xl bg-slate-900 p-7 text-white shadow-sm">
                  <p className="text-sm font-medium text-teal-200">{bufferResult.buffer_type === "acidic" ? "Acidic buffer composition" : "Basic buffer composition"}</p>
                  <p className="mt-2 text-3xl font-bold">Target pH {bufferResult.target_ph.toFixed(4)}</p>
                  <p className="mt-2 text-sm text-slate-300">Conjugate-pair ratio: {formatMoleValue(bufferResult.conjugate_pair_ratio, "ratio")}:1</p>
                  <p className="mt-1 text-sm text-slate-300">Total buffer: {formatMoleValue(bufferResult.total_concentration_mol_l, "mol/L")} mol/L · final volume: {formatMoleValue(bufferResult.final_volume_l, "L")} L</p>
                </div>
                <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
                  <h2 className="text-lg font-semibold text-slate-950">Required conjugate-pair components</h2>
                  <div className="mt-4 grid gap-3 sm:grid-cols-2">
                    <div className="rounded-xl bg-slate-50 p-4"><p className="text-xs font-medium text-slate-500">{bufferResult.buffer_type === "acidic" ? "Weak acid (HA)" : "Conjugate acid (BH+)"}</p><p className="mt-1 text-xl font-semibold text-slate-950">{formatMoleValue(bufferResult.acid_form_amount_mol, "mol")} mol</p><p className="mt-1 text-xs text-slate-600">{formatMoleValue(bufferResult.acid_form_concentration_mol_l, "mol/L")} mol/L</p>{bufferResult.acid_form_mass_g != null && <p className="mt-2 text-sm font-semibold text-teal-800">{formatMoleValue(bufferResult.acid_form_mass_g, "g")} g</p>}</div>
                    <div className="rounded-xl bg-slate-50 p-4"><p className="text-xs font-medium text-slate-500">{bufferResult.buffer_type === "acidic" ? "Conjugate base (A-)" : "Weak base (B)"}</p><p className="mt-1 text-xl font-semibold text-slate-950">{formatMoleValue(bufferResult.base_form_amount_mol, "mol")} mol</p><p className="mt-1 text-xs text-slate-600">{formatMoleValue(bufferResult.base_form_concentration_mol_l, "mol/L")} mol/L</p>{bufferResult.base_form_mass_g != null && <p className="mt-2 text-sm font-semibold text-teal-800">{formatMoleValue(bufferResult.base_form_mass_g, "g")} g</p>}</div>
                  </div>
                  <p className="mt-3 text-xs leading-5 text-slate-500">Masses are shown only when both molar masses were supplied.</p>
                </div>
                <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm"><h2 className="text-lg font-semibold text-slate-950">Calculation steps</h2><ol className="mt-4 space-y-3">{bufferResult.calculation_steps.map((step,index)=><li key={index} className="flex gap-3 text-sm leading-6 text-slate-700"><span className="flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-teal-50 text-xs font-semibold text-teal-800">{index+1}</span><span>{step}</span></li>)}</ol></div>
                <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm"><h2 className="text-lg font-semibold text-slate-950">Preparation instructions</h2><ol className="mt-4 list-decimal space-y-2 pl-5 text-sm leading-6 text-slate-700">{bufferResult.preparation_instructions.map((step,index)=><li key={index}>{step}</li>)}</ol></div>
                <div className="rounded-xl border border-amber-200 bg-amber-50 p-5"><h3 className="text-sm font-semibold text-amber-950">Scientific notes and limitations</h3><ul className="mt-2 list-disc space-y-1 pl-5 text-sm leading-6 text-amber-900">{bufferResult.notes.map((note,index)=><li key={index}>{note}</li>)}</ul></div>
              </>
            )}

            {acidBaseResult && (
              <>
                <div className="rounded-2xl bg-slate-900 p-7 text-white shadow-sm">
                  <p className="text-sm font-medium text-teal-200">{acidBaseResult.kind === "ph" ? "Calculated pH" : "Calculated pOH"}</p>
                  <div className="mt-3 flex flex-wrap items-baseline gap-3">
                    <span className="break-all text-4xl font-bold tracking-tight sm:text-5xl">{acidBaseResult.calculated_value.toFixed(6)}</span>
                    <span className="text-lg text-slate-300">{acidBaseResult.kind === "ph" ? "pH" : "pOH"}</span>
                  </div>
                  <p className="mt-3 text-sm text-slate-300">Ion concentration: {formatMoleValue(acidBaseResult.ion_concentration_mol_l, "mol/L")} mol/L</p>
                </div>
                <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
                  <h2 className="text-lg font-semibold text-slate-950">Calculation steps</h2>
                  <ol className="mt-4 space-y-3">{acidBaseResult.calculation_steps.map((step, index) => (
                    <li key={index} className="flex gap-3 text-sm leading-6 text-slate-700"><span className="flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-teal-50 text-xs font-semibold text-teal-800">{index + 1}</span><span className="break-words">{step}</span></li>
                  ))}</ol>
                </div>
                <div className="rounded-xl border border-amber-200 bg-amber-50 p-5">
                  <h3 className="text-sm font-semibold text-amber-950">Scientific notes and limitations</h3>
                  <ul className="mt-2 list-disc space-y-1 pl-5 text-sm leading-6 text-amber-900">{acidBaseResult.notes.map((note, index) => <li key={index}>{note}</li>)}</ul>
                </div>
              </>
            )}

            {ionConcentrationResult && (
              <>
                <div className="rounded-2xl bg-slate-900 p-7 text-white shadow-sm">
                  <p className="text-sm font-medium text-teal-200">{ionConcentrationResult.kind === "hydrogen_ion" ? "Estimated hydrogen-ion concentration [H+]" : "Estimated hydroxide-ion concentration [OH-]"}</p>
                  <div className="mt-3 break-all text-4xl font-bold tracking-tight sm:text-5xl">{formatMoleValue(ionConcentrationResult.concentration_mol_l, "mol/L")}</div>
                  <p className="mt-2 text-sm text-slate-300">mol/L</p>
                  <div className="mt-5 grid grid-cols-1 gap-3 text-sm sm:grid-cols-3">
                    <div className="rounded-xl bg-white/10 p-3"><p className="text-slate-300">mmol/L</p><p className="mt-1 font-semibold">{formatMoleValue(ionConcentrationResult.concentration_mmol_l, "mmol/L")}</p></div>
                    <div className="rounded-xl bg-white/10 p-3"><p className="text-slate-300">?mol/L</p><p className="mt-1 font-semibold">{formatMoleValue(ionConcentrationResult.concentration_umol_l, "umol/L")}</p></div>
                    <div className="rounded-xl bg-white/10 p-3"><p className="text-slate-300">nmol/L</p><p className="mt-1 font-semibold">{formatMoleValue(ionConcentrationResult.concentration_nmol_l, "nmol/L")}</p></div>
                  </div>
                </div>
                <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
                  <h2 className="text-lg font-semibold text-slate-950">Calculation steps</h2>
                  <ol className="mt-4 space-y-3">{ionConcentrationResult.calculation_steps.map((step, index) => (
                    <li key={index} className="flex gap-3 text-sm leading-6 text-slate-700"><span className="flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-teal-50 text-xs font-semibold text-teal-800">{index + 1}</span><span className="break-words">{step}</span></li>
                  ))}</ol>
                </div>
                <div className="rounded-xl border border-amber-200 bg-amber-50 p-5">
                  <h3 className="text-sm font-semibold text-amber-950">Scientific notes and limitations</h3>
                  <ul className="mt-2 list-disc space-y-1 pl-5 text-sm leading-6 text-amber-900">{ionConcentrationResult.notes.map((note, index) => <li key={index}>{note}</li>)}</ul>
                </div>
              </>
            )}

            {titrationResult && category === "titration" && (() => {
              const result = (titrationResult.result ?? {}) as Record<string, unknown>;
              const steps = Array.isArray(titrationResult.calculation_steps) ? titrationResult.calculation_steps as string[] : [];
              const notes = Array.isArray(titrationResult.notes) ? titrationResult.notes as string[] : [];
              const curvePoints = Array.isArray(result.points) ? result.points as Record<string, unknown>[] : [];
              const summary = Object.entries(result).filter(([key, value]) => key !== "points" && (typeof value === "number" || typeof value === "string" || typeof value === "boolean"));
              const label = (key: string) => key.replace(/_/g, " ").replace(/\b\w/g, (letter) => letter.toUpperCase());
              const display = (value: unknown) => typeof value === "number" ? Number(value.toPrecision(7)).toLocaleString("en-US", { maximumFractionDigits: 7 }) : String(value);
              return (
                <div className="space-y-5">
                  <section className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <h2 className="text-lg font-semibold text-slate-950">Titration results</h2>
                      <span className="rounded-full bg-teal-50 px-3 py-1 text-xs font-semibold text-teal-800">Calculation complete</span>
                    </div>
                    {summary.length > 0 ? (
                      <div className="mt-5 grid gap-3 sm:grid-cols-2 xl:grid-cols-3">
                        {summary.map(([key, value]) => (
                          <div key={key} className="rounded-xl border border-slate-200 bg-slate-50 p-4">
                            <p className="text-xs font-medium uppercase tracking-wide text-slate-500">{label(key)}</p>
                            <p className="mt-2 break-words text-xl font-semibold text-slate-950">{display(value)}</p>
                          </div>
                        ))}
                      </div>
                    ) : <p className="mt-3 text-sm text-slate-600">The calculation returned no scalar result fields.</p>}
                  </section>
                  {curvePoints.length > 0 && (
                    <section className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
                      <h3 className="text-base font-semibold text-slate-950">Titration curve data</h3>
                      <p className="mt-1 text-sm text-slate-500">Theoretical pH values at each titrant volume.</p>
                      <div className="mt-4 max-h-80 overflow-auto rounded-xl border border-slate-200">
                        <table className="w-full text-left text-sm">
                          <thead className="sticky top-0 bg-slate-100 text-xs uppercase tracking-wide text-slate-600">
                            <tr>{Object.keys(curvePoints[0]).map((key) => <th key={key} className="px-4 py-3">{label(key)}</th>)}</tr>
                          </thead>
                          <tbody>{curvePoints.map((point, index) => (
                            <tr key={index} className="border-t border-slate-100">
                              {Object.values(point).map((value, cell) => <td key={cell} className="px-4 py-2 tabular-nums text-slate-700">{display(value)}</td>)}
                            </tr>
                          ))}</tbody>
                        </table>
                      </div>
                    </section>
                  )}
                  {steps.length > 0 && (
                    <section className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
                      <h3 className="text-base font-semibold text-slate-950">Calculation steps</h3>
                      <ol className="mt-4 space-y-3">{steps.map((step, index) => (
                        <li key={index} className="flex gap-3 text-sm leading-6 text-slate-700">
                          <span className="flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-teal-50 text-xs font-semibold text-teal-800">{index + 1}</span>
                          <span>{step}</span>
                        </li>
                      ))}</ol>
                    </section>
                  )}
                  {notes.length > 0 && (
                    <section className="rounded-2xl border border-amber-200 bg-amber-50 p-5">
                      <h3 className="text-sm font-semibold text-amber-950">Scientific notes and limitations</h3>
                      <ul className="mt-2 list-disc space-y-1 pl-5 text-sm leading-6 text-amber-900">{notes.map((note, index) => <li key={index}>{note}</li>)}</ul>
                    </section>
                  )}
                </div>
              );
            })()}
            {molecularResult && (
              <>
                <div className="rounded-2xl bg-slate-900 p-7 text-white shadow-sm">
                  <p className="text-sm font-medium text-teal-200">Molar mass of {molecularResult.formula}</p>
                  <div className="mt-3 flex flex-wrap items-baseline gap-3">
                    <span className="text-4xl font-bold tracking-tight sm:text-5xl">
                      {formatMolarMass(molecularResult.molar_mass_g_mol)}
                    </span>
                    <span className="text-lg text-slate-300">{molecularResult.unit}</span>
                  </div>
                  <p className="mt-4 text-sm text-slate-300">Calculated from representative atomic weights.</p>
                </div>
                <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
                  <h2 className="text-lg font-semibold text-slate-950">Elemental composition</h2>
                  <div className="mt-4 overflow-x-auto">
                    <table className="w-full text-left text-sm">
                      <thead>
                        <tr className="border-b border-slate-200 text-xs uppercase tracking-wide text-slate-500">
                          <th className="pb-3 pr-4 font-semibold">Element</th>
                          <th className="pb-3 pr-4 text-right font-semibold">Atoms</th>
                          <th className="pb-3 text-right font-semibold">Contribution (g/mol)</th>
                        </tr>
                      </thead>
                      <tbody>
                        {Object.entries(molecularResult.element_counts).map(([element, count]) => (
                          <tr key={element} className="border-b border-slate-100 last:border-0">
                            <td className="py-3 pr-4 font-semibold text-slate-900">{element}</td>
                            <td className="py-3 pr-4 text-right tabular-nums text-slate-600">{count}</td>
                            <td className="py-3 text-right tabular-nums text-slate-700">
                              {formatMolarMass(molecularResult.atomic_weight_contributions[element])}
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </div>
                <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
                  <h2 className="text-lg font-semibold text-slate-950">Calculation steps</h2>
                  <ol className="mt-4 space-y-3">
                    {molecularResult.calculation_steps.map((step, index) => (
                      <li key={index} className="flex gap-3 text-sm leading-6 text-slate-700">
                        <span className="flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-teal-50 text-xs font-semibold text-teal-800">{index + 1}</span>
                        <span className="break-words">{step}</span>
                      </li>
                    ))}
                  </ol>
                </div>
                <div className="rounded-xl border border-amber-200 bg-amber-50 p-5">
                  <h3 className="text-sm font-semibold text-amber-950">Scientific notes and limitations</h3>
                  <ul className="mt-2 list-disc space-y-1 pl-5 text-sm leading-6 text-amber-900">
                    {molecularResult.notes.map((note, index) => <li key={index}>{note}</li>)}
                  </ul>
                  <p className="mt-3 border-t border-amber-200 pt-3 text-xs leading-5 text-amber-900">
                    Atomic-weight source: {molecularResult.atomic_weight_source}
                  </p>
                </div>
              </>
            )}

            {moleResult && (
              <>
                <div className="rounded-2xl bg-slate-900 p-7 text-white shadow-sm">
                  <p className="text-sm font-medium text-teal-200">Calculated result</p>
                  <div className="mt-3 flex flex-wrap items-baseline gap-3">
                    <span className="break-all text-4xl font-bold tracking-tight sm:text-5xl">
                      {formatMoleValue(moleResult.result_quantity, moleResult.result_unit)}
                    </span>
                    <span className="text-lg text-slate-300">{moleResult.result_unit}</span>
                  </div>
                  <p className="mt-4 text-sm text-slate-300">
                    {modeLabels[moleResult.mode]}{moleResult.formula ? ` Â· ${moleResult.formula}` : ""}
                  </p>
                </div>
                {moleResult.molar_mass_g_mol !== null && (
                  <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
                    <p className="text-sm text-slate-500">Molar mass used</p>
                    <p className="mt-1 text-2xl font-semibold text-slate-950">
                      {formatMoleValue(moleResult.molar_mass_g_mol, "g/mol")} g/mol
                    </p>
                  </div>
                )}
                <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
                  <h2 className="text-lg font-semibold text-slate-950">Calculation steps</h2>
                  <ol className="mt-4 space-y-3">
                    {moleResult.calculation_steps.map((step, index) => (
                      <li key={index} className="flex gap-3 text-sm leading-6 text-slate-700">
                        <span className="flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-teal-50 text-xs font-semibold text-teal-800">{index + 1}</span>
                        <span className="break-words">{step}</span>
                      </li>
                    ))}
                  </ol>
                </div>
                <div className="rounded-xl border border-amber-200 bg-amber-50 p-5">
                  <h3 className="text-sm font-semibold text-amber-950">Scientific notes</h3>
                  <ul className="mt-2 list-disc space-y-1 pl-5 text-sm leading-6 text-amber-900">
                    {moleResult.notes.map((note, index) => <li key={index}>{note}</li>)}
                  </ul>
                  <p className="mt-3 border-t border-amber-200 pt-3 text-xs leading-5 text-amber-900">
                    Reference: {moleResult.constant_source}
                  </p>
                </div>
              </>
            )}

            {reagentResult && (
              <>
                <div className="rounded-2xl bg-slate-900 p-7 text-white shadow-sm">
                  <p className="text-sm font-medium text-teal-200">{reagentResult.mode === "limiting_reagent" ? "Limiting reagent" : "Excess reagent analysis"}</p>
                  <h2 className="mt-2 text-2xl font-bold">{reagentResult.limiting_reagents.join(", ")}</h2>
                  <p className="mt-2 text-sm text-slate-300">Validated reaction: {reagentResult.balanced_equation}</p>
                  <p className="mt-2 text-sm text-slate-300">Reaction extent: {formatMoleValue(reagentResult.reaction_extent_mol, "mol")} mol</p>
                </div>
                <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
                  <h2 className="text-lg font-semibold text-slate-950">Reactant consumption and remaining amounts</h2>
                  <div className="mt-4 space-y-3">
                    {reagentResult.reactants.map((item) => (
                      <div key={item.formula} className="rounded-xl bg-slate-50 p-4">
                        <div className="flex flex-wrap items-center justify-between gap-2">
                          <p className="font-semibold text-slate-900">{item.formula} <span className="text-xs font-normal text-slate-500">coefficient {item.coefficient}</span></p>
                          <span className={"rounded-full px-2 py-1 text-xs font-semibold " + (item.is_limiting ? "bg-rose-100 text-rose-800" : item.is_excess ? "bg-amber-100 text-amber-800" : "bg-slate-200 text-slate-700")}>{item.is_limiting ? "Limiting" : item.is_excess ? "Excess" : "Fully consumed"}</span>
                        </div>
                        <div className="mt-3 grid grid-cols-2 gap-3 text-sm sm:grid-cols-3">
                          <div><p className="text-xs text-slate-500">Initial</p><p className="font-semibold">{formatMoleValue(item.amount_mol, "mol")} mol</p></div>
                          <div><p className="text-xs text-slate-500">Consumed</p><p className="font-semibold">{formatMoleValue(item.consumed_mol, "mol")} mol</p></div>
                          <div><p className="text-xs text-slate-500">Remaining</p><p className="font-semibold">{formatMoleValue(item.remaining_mol, "mol")} mol</p><p className="text-xs text-slate-500">{formatMoleValue(item.remaining_mass_g, "g")} g</p></div>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
                <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
                  <h2 className="text-lg font-semibold text-slate-950">Theoretical product amounts</h2>
                  <div className="mt-4 space-y-3">
                    {reagentResult.products.map((item) => (
                      <div key={item.formula} className="flex flex-wrap items-center justify-between gap-3 rounded-xl bg-slate-50 p-4">
                        <div><p className="font-semibold text-slate-900">{item.formula}</p><p className="text-xs text-slate-500">Coefficient {item.coefficient}</p></div>
                        <div className="text-right"><p className="font-semibold tabular-nums">{formatMoleValue(item.theoretical_amount_mol, "mol")} mol</p><p className="text-xs text-slate-500">{formatMoleValue(item.theoretical_mass_g, "g")} g</p></div>
                      </div>
                    ))}
                  </div>
                </div>
                <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
                  <h2 className="text-lg font-semibold text-slate-950">Calculation steps</h2>
                  <ol className="mt-4 space-y-3">{reagentResult.calculation_steps.map((step, index) => (
                    <li key={index} className="flex gap-3 text-sm leading-6 text-slate-700"><span className="flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-teal-50 text-xs font-semibold text-teal-800">{index + 1}</span><span className="break-words">{step}</span></li>
                  ))}</ol>
                </div>
                <div className="rounded-xl border border-amber-200 bg-amber-50 p-5">
                  <h3 className="text-sm font-semibold text-amber-950">Scientific notes and limitations</h3>
                  <ul className="mt-2 list-disc space-y-1 pl-5 text-sm leading-6 text-amber-900">{reagentResult.notes.map((note, index) => <li key={index}>{note}</li>)}</ul>
                </div>
              </>
            )}


            {yieldResult && (
              <>
                <div className="rounded-2xl bg-slate-900 p-7 text-white shadow-sm">
                  <p className="text-sm font-medium text-teal-200">{yieldResult.mode === "theoretical_yield" ? "Theoretical yield" : "Percentage yield"}</p>
                  <h2 className="mt-2 text-3xl font-bold">{yieldResult.percentage_yield === null ? formatMoleValue(yieldResult.theoretical_amount_mol, "mol") + " mol" : formatMoleValue(yieldResult.percentage_yield, "%") + " %"}</h2>
                  <p className="mt-2 text-sm text-slate-300">Product: {yieldResult.product_formula} · Limiting reagent: {yieldResult.limiting_reagents.join(", ")}</p>
                  <p className="mt-1 text-sm text-slate-300">Theoretical yield: {formatMoleValue(yieldResult.theoretical_mass_g, "g")} g ({formatMoleValue(yieldResult.theoretical_amount_mol, "mol")} mol)</p>
                  {yieldResult.actual_amount_mol !== null && <p className="mt-1 text-sm text-slate-300">Actual yield: {formatMoleValue(yieldResult.actual_amount_mol, "mol")} mol</p>}
                  <p className="mt-2 text-xs text-slate-400">{yieldResult.balanced_equation}</p>
                </div>
                <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
                  <h2 className="text-lg font-semibold text-slate-950">Calculation steps</h2>
                  <ol className="mt-4 space-y-3">{yieldResult.calculation_steps.map((step, index) => <li key={index} className="flex gap-3 text-sm leading-6 text-slate-700"><span className="flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-teal-50 text-xs font-semibold text-teal-800">{index + 1}</span><span>{step}</span></li>)}</ol>
                </div>
                <div className="rounded-xl border border-amber-200 bg-amber-50 p-5"><h3 className="text-sm font-semibold text-amber-950">Scientific notes</h3><ul className="mt-2 list-disc space-y-1 pl-5 text-sm leading-6 text-amber-900">{yieldResult.notes.map((note, index) => <li key={index}>{note}</li>)}</ul></div>
              </>
            )}

            {massToMassResult && (
              <>
                <div className="rounded-2xl bg-slate-900 p-7 text-white shadow-sm">
                  <p className="text-sm font-medium text-teal-200">Mass-to-mass stoichiometry</p>
                  <h2 className="mt-2 text-2xl font-bold">{massToMassResult.basis_reactant}: {formatMoleValue(massToMassResult.input_mass_g, "g")} g</h2>
                  <p className="mt-2 text-sm text-slate-300">{massToMassResult.balanced_equation}</p>
                  <p className="mt-1 text-sm text-slate-300">Known reactant amount: {formatMoleValue(massToMassResult.input_amount_mol, "mol")} mol</p>
                </div>
                <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
                  <h2 className="text-lg font-semibold text-slate-950">Stoichiometric reactant masses</h2>
                  <div className="mt-4 space-y-3">
                    {massToMassResult.reactants.map((item) => (
                      <div key={item.formula} className="flex flex-wrap items-center justify-between gap-3 rounded-xl bg-slate-50 p-4">
                        <div><p className="font-semibold text-slate-900">{item.formula}</p><p className="text-xs text-slate-500">Coefficient {item.coefficient} · {formatMoleValue(item.amount_mol, "mol")} mol</p></div>
                        <div className="text-right"><p className="font-semibold tabular-nums">{formatMoleValue(item.mass_g, "g")} g</p><p className="text-xs text-slate-500">{formatMoleValue(item.molar_mass_g_mol, "g/mol")} g/mol</p></div>
                      </div>
                    ))}
                  </div>
                </div>
                <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
                  <h2 className="text-lg font-semibold text-slate-950">Theoretical product masses</h2>
                  <div className="mt-4 space-y-3">
                    {massToMassResult.products.map((item) => (
                      <div key={item.formula} className="flex flex-wrap items-center justify-between gap-3 rounded-xl bg-slate-50 p-4">
                        <div><p className="font-semibold text-slate-900">{item.formula}</p><p className="text-xs text-slate-500">Coefficient {item.coefficient} · {formatMoleValue(item.amount_mol, "mol")} mol</p></div>
                        <div className="text-right"><p className="font-semibold tabular-nums">{formatMoleValue(item.mass_g, "g")} g</p><p className="text-xs text-slate-500">{formatMoleValue(item.molar_mass_g_mol, "g/mol")} g/mol</p></div>
                      </div>
                    ))}
                  </div>
                </div>
                <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
                  <h2 className="text-lg font-semibold text-slate-950">Calculation steps</h2>
                  <ol className="mt-4 space-y-3">{massToMassResult.calculation_steps.map((step, index) => (
                    <li key={index} className="flex gap-3 text-sm leading-6 text-slate-700"><span className="flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-teal-50 text-xs font-semibold text-teal-800">{index + 1}</span><span className="break-words">{step}</span></li>
                  ))}</ol>
                </div>
                <div className="rounded-xl border border-amber-200 bg-amber-50 p-5">
                  <h3 className="text-sm font-semibold text-amber-950">Scientific notes and limitations</h3>
                  <ul className="mt-2 list-disc space-y-1 pl-5 text-sm leading-6 text-amber-900">{massToMassResult.notes.map((note, index) => <li key={index}>{note}</li>)}</ul>
                </div>
              </>
            )}

            {balanceResult && (
              <>
                <div className="rounded-2xl bg-slate-900 p-7 text-white shadow-sm">
                  <p className="text-sm font-medium text-teal-200">Balanced chemical equation</p>
                  <h2 className="mt-3 break-words text-2xl font-bold leading-relaxed">{balanceResult.balanced_equation}</h2>
                </div>
                <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
                  <h2 className="text-lg font-semibold text-slate-950">Atom conservation check</h2>
                  <div className="mt-4 space-y-2">{Object.entries(balanceResult.atom_counts).map(([element, counts]) => <div key={element} className="flex items-center justify-between rounded-lg bg-slate-50 px-4 py-3 text-sm"><span className="font-semibold">{element}</span><span>Reactants: {counts.reactants}</span><span>Products: {counts.products}</span><span className="font-semibold text-teal-700">{counts.reactants === counts.products ? "Balanced" : "Mismatch"}</span></div>)}</div>
                </div>
                <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm"><h2 className="text-lg font-semibold text-slate-950">Balancing steps</h2><ol className="mt-4 space-y-3">{balanceResult.calculation_steps.map((step, index) => <li key={index} className="flex gap-3 text-sm leading-6 text-slate-700"><span className="flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-teal-50 text-xs font-semibold text-teal-800">{index + 1}</span><span>{step}</span></li>)}</ol></div>
                <div className="rounded-xl border border-amber-200 bg-amber-50 p-5"><h3 className="text-sm font-semibold text-amber-950">Scientific notes and limitations</h3><ul className="mt-2 list-disc space-y-1 pl-5 text-sm leading-6 text-amber-900">{balanceResult.notes.map((note, index) => <li key={index}>{note}</li>)}</ul></div>
              </>
            )}

            {molarityResult && (
              <>
                <div className="rounded-2xl bg-slate-900 p-7 text-white shadow-sm">
                  <p className="text-sm font-medium text-teal-200">Molar concentration</p>
                  <div className="mt-3 flex flex-wrap items-baseline gap-3">
                    <span className="break-all text-4xl font-bold tracking-tight sm:text-5xl">{formatMoleValue(molarityResult.concentration_mol_l, "mol/L")}</span>
                    <span className="text-lg text-slate-300">mol/L (M)</span>
                  </div>
                  <p className="mt-3 text-sm text-slate-300">{formatMoleValue(molarityResult.concentration_mmol_l, "mmol/L")} mmol/L (mM)</p>
                  <p className="mt-3 text-sm text-slate-300">{molarityResult.basis === "mass" ? "From " + molarityResult.formula + " solute mass" : "From amount of substance"} ? final volume {molarityResult.volume} {molarityResult.volume_unit}</p>
                </div>
                <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
                  <h2 className="text-lg font-semibold text-slate-950">Calculation steps</h2>
                  <ol className="mt-4 space-y-3">{molarityResult.calculation_steps.map((step, index) => (
                    <li key={index} className="flex gap-3 text-sm leading-6 text-slate-700"><span className="flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-teal-50 text-xs font-semibold text-teal-800">{index + 1}</span><span className="break-words">{step}</span></li>
                  ))}</ol>
                </div>
                {molarityResult.molar_mass_g_mol !== null && <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm"><p className="text-sm text-slate-500">Molar mass used</p><p className="mt-1 text-xl font-semibold text-slate-950">{formatMoleValue(molarityResult.molar_mass_g_mol, "g/mol")} g/mol</p></div>}
                <div className="rounded-xl border border-amber-200 bg-amber-50 p-5">
                  <h3 className="text-sm font-semibold text-amber-950">Scientific notes</h3>
                  <ul className="mt-2 list-disc space-y-1 pl-5 text-sm leading-6 text-amber-900">{molarityResult.notes.map((note, index) => <li key={index}>{note}</li>)}</ul>
                  <p className="mt-3 border-t border-amber-200 pt-3 text-xs leading-5 text-amber-900">Calculation source: {molarityResult.source}</p>
                </div>
              </>
            )}

            {molalityResult && (
              <>
                <div className="rounded-2xl bg-slate-900 p-7 text-white shadow-sm">
                  <p className="text-sm font-medium text-teal-200">Molal concentration</p>
                  <div className="mt-3 flex flex-wrap items-baseline gap-3">
                    <span className="break-all text-4xl font-bold tracking-tight sm:text-5xl">{formatMoleValue(molalityResult.molality_mol_kg, "mol/kg")}</span>
                    <span className="text-lg text-slate-300">mol/kg</span>
                  </div>
                  <p className="mt-3 text-sm text-slate-300">{formatMoleValue(molalityResult.molality_mmol_kg, "mmol/kg")} mmol/kg</p>
                  <p className="mt-3 text-sm text-slate-300">{molalityResult.basis === "mass" ? "From " + molalityResult.formula + " solute mass" : "From amount of substance"} ? solvent mass {molalityResult.solvent_mass} {molalityResult.solvent_mass_unit}</p>
                </div>
                <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
                  <h2 className="text-lg font-semibold text-slate-950">Calculation steps</h2>
                  <ol className="mt-4 space-y-3">{molalityResult.calculation_steps.map((step, index) => (
                    <li key={index} className="flex gap-3 text-sm leading-6 text-slate-700"><span className="flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-teal-50 text-xs font-semibold text-teal-800">{index + 1}</span><span className="break-words">{step}</span></li>
                  ))}</ol>
                </div>
                {molalityResult.molar_mass_g_mol !== null && <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm"><p className="text-sm text-slate-500">Molar mass used</p><p className="mt-1 text-xl font-semibold text-slate-950">{formatMoleValue(molalityResult.molar_mass_g_mol, "g/mol")} g/mol</p></div>}
                <div className="rounded-xl border border-amber-200 bg-amber-50 p-5">
                  <h3 className="text-sm font-semibold text-amber-950">Scientific notes</h3>
                  <ul className="mt-2 list-disc space-y-1 pl-5 text-sm leading-6 text-amber-900">{molalityResult.notes.map((note, index) => <li key={index}>{note}</li>)}</ul>
                  <p className="mt-3 border-t border-amber-200 pt-3 text-xs leading-5 text-amber-900">Calculation source: {molalityResult.source}</p>
                </div>
              </>
            )}

            {normalityResult && (
              <>
                <div className="rounded-2xl bg-slate-900 p-7 text-white shadow-sm">
                  <p className="text-sm font-medium text-teal-200">Normality</p>
                  <div className="mt-3 flex flex-wrap items-baseline gap-3">
                    <span className="break-all text-4xl font-bold tracking-tight sm:text-5xl">{formatMoleValue(normalityResult.normality_eq_l, "eq/L")}</span>
                    <span className="text-lg text-slate-300">N (eq/L)</span>
                  </div>
                  <p className="mt-3 text-sm text-slate-300">{formatMoleValue(normalityResult.normality_meq_l, "meq/L")} meq/L Â· n-factor {normalityResult.n_factor}</p>
                  <p className="mt-2 text-sm text-slate-300">Molarity: {formatMoleValue(normalityResult.molarity_mol_l, "mol/L")} mol/L</p>
                </div>
                <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
                  <h2 className="text-lg font-semibold text-slate-950">Calculation steps</h2>
                  <ol className="mt-4 space-y-3">{normalityResult.calculation_steps.map((step, index) => (
                    <li key={index} className="flex gap-3 text-sm leading-6 text-slate-700"><span className="flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-teal-50 text-xs font-semibold text-teal-800">{index + 1}</span><span className="break-words">{step}</span></li>
                  ))}</ol>
                </div>
                {normalityResult.molar_mass_g_mol !== null && <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm"><p className="text-sm text-slate-500">Molar mass used</p><p className="mt-1 text-xl font-semibold text-slate-950">{formatMoleValue(normalityResult.molar_mass_g_mol, "g/mol")} g/mol</p></div>}
                <div className="rounded-xl border border-amber-200 bg-amber-50 p-5">
                  <h3 className="text-sm font-semibold text-amber-950">Scientific notes</h3>
                  <ul className="mt-2 list-disc space-y-1 pl-5 text-sm leading-6 text-amber-900">{normalityResult.notes.map((note, index) => <li key={index}>{note}</li>)}</ul>
                  <p className="mt-3 border-t border-amber-200 pt-3 text-xs leading-5 text-amber-900">Calculation source: {normalityResult.source}</p>
                </div>
              </>
            )}

            {solutionPreparationResult && (
              <>
                <div className="rounded-2xl bg-slate-900 p-7 text-white shadow-sm">
                  <p className="text-sm font-medium text-teal-200">{solutionPreparationResult.mode === "solid" ? "Required solid solute mass" : "Required stock-solution aliquot"}</p>
                  {solutionPreparationResult.mode === "solid" ? (
                    <>
                      <div className="mt-3 flex flex-wrap items-baseline gap-3">
                        <span className="break-all text-4xl font-bold tracking-tight sm:text-5xl">{formatMoleValue(solutionPreparationResult.required_mass_g ?? 0, "g")}</span>
                        <span className="text-lg text-slate-300">g</span>
                      </div>
                      <p className="mt-3 text-sm text-slate-300">{solutionPreparationResult.formula} Â· {formatMoleValue(solutionPreparationResult.required_amount_mol, "mol")} mol required</p>
                    </>
                  ) : (
                    <>
                      <div className="mt-3 flex flex-wrap items-baseline gap-3">
                        <span className="break-all text-4xl font-bold tracking-tight sm:text-5xl">{formatMoleValue(solutionPreparationResult.stock_aliquot_ml ?? 0, "mL")}</span>
                        <span className="text-lg text-slate-300">mL stock</span>
                      </div>
                      <p className="mt-3 text-sm text-slate-300">Ideal volume difference: {formatMoleValue((solutionPreparationResult.estimated_diluent_volume_l ?? 0) * 1000, "mL")} mL</p>
                    </>
                  )}
                  <p className="mt-3 text-sm text-slate-300">Target: {solutionPreparationResult.target_concentration} {solutionPreparationResult.target_concentration_unit} Â· final volume: {solutionPreparationResult.final_volume} {solutionPreparationResult.final_volume_unit}</p>
                </div>
                {solutionPreparationResult.molar_mass_g_mol !== null && (
                  <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
                    <p className="text-sm text-slate-500">Molar mass used</p>
                    <p className="mt-1 text-xl font-semibold text-slate-950">{formatMoleValue(solutionPreparationResult.molar_mass_g_mol, "g/mol")} g/mol</p>
                  </div>
                )}
                <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
                  <h2 className="text-lg font-semibold text-slate-950">Preparation instructions and calculation steps</h2>
                  <ol className="mt-4 space-y-3">{solutionPreparationResult.calculation_steps.map((step, index) => (
                    <li key={index} className="flex gap-3 text-sm leading-6 text-slate-700"><span className="flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-teal-50 text-xs font-semibold text-teal-800">{index + 1}</span><span className="break-words">{step}</span></li>
                  ))}</ol>
                </div>
                <div className="rounded-xl border border-amber-200 bg-amber-50 p-5">
                  <h3 className="text-sm font-semibold text-amber-950">Scientific notes and limitations</h3>
                  <ul className="mt-2 list-disc space-y-1 pl-5 text-sm leading-6 text-amber-900">{solutionPreparationResult.notes.map((note, index) => <li key={index}>{note}</li>)}</ul>
                </div>
              </>
            )}

            {massConcentrationResult && (
              <>
                <div className="rounded-2xl bg-slate-900 p-7 text-white shadow-sm">
                  <p className="text-sm font-medium text-teal-200">Mass concentration</p>
                  <div className="mt-3 flex flex-wrap items-baseline gap-3">
                    <span className="break-all text-4xl font-bold tracking-tight sm:text-5xl">{formatMoleValue(massConcentrationResult.concentration_mg_l, "mg/L")}</span>
                    <span className="text-lg text-slate-300">mg/L</span>
                  </div>
                  <p className="mt-3 text-sm text-slate-300">{formatMoleValue(massConcentrationResult.concentration_g_l, "g/L")} g/L Â· {formatMoleValue(massConcentrationResult.concentration_ug_l, "ug/L")} Âµg/L</p>
                </div>
                <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
                  <h2 className="text-lg font-semibold text-slate-950">Equivalent concentration units</h2>
                  <div className="mt-4 grid grid-cols-1 gap-3 sm:grid-cols-2">
                    {[
                      ["g/L", massConcentrationResult.concentration_g_l],
                      ["mg/L", massConcentrationResult.concentration_mg_l],
                      ["Âµg/L", massConcentrationResult.concentration_ug_l],
                      ["kg/mÂ³", massConcentrationResult.concentration_kg_m3],
                      ["mg/mL", massConcentrationResult.concentration_mg_ml],
                      ["Âµg/mL", massConcentrationResult.concentration_ug_ml],
                      ["g/mL", massConcentrationResult.concentration_g_ml],
                    ].map(([label, value]) => (
                      <div key={String(label)} className="rounded-xl bg-slate-50 p-3">
                        <p className="text-xs font-medium text-slate-500">{label}</p>
                        <p className="mt-1 break-all text-lg font-semibold tabular-nums text-slate-900">{formatMoleValue(Number(value), String(label))}</p>
                      </div>
                    ))}
                  </div>
                </div>
                <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
                  <h2 className="text-lg font-semibold text-slate-950">Calculation steps</h2>
                  <ol className="mt-4 space-y-3">{massConcentrationResult.calculation_steps.map((step, index) => (
                    <li key={index} className="flex gap-3 text-sm leading-6 text-slate-700"><span className="flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-teal-50 text-xs font-semibold text-teal-800">{index + 1}</span><span className="break-words">{step}</span></li>
                  ))}</ol>
                </div>
                <div className="rounded-xl border border-amber-200 bg-amber-50 p-5">
                  <h3 className="text-sm font-semibold text-amber-950">Scientific notes and limitations</h3>
                  <ul className="mt-2 list-disc space-y-1 pl-5 text-sm leading-6 text-amber-900">{massConcentrationResult.notes.map((note, index) => <li key={index}>{note}</li>)}</ul>
                </div>
              </>
            )}

            {ppmPpbResult && (
              <>
                <div className="rounded-2xl bg-slate-900 p-7 text-white shadow-sm">
                  <p className="text-sm font-medium text-teal-200">{ppmPpbResult.basis === "mass_fraction" ? "Mass-fraction concentration" : "Mass concentration"}</p>
                  {ppmPpbResult.basis === "mass_fraction" ? (
                    <>
                      <div className="mt-3"><p className="text-sm text-slate-300">Parts per million</p><p className="break-all text-4xl font-bold tracking-tight sm:text-5xl">{formatMoleValue(ppmPpbResult.ppm ?? 0, "ppm")} <span className="text-lg text-slate-300">ppm</span></p></div>
                      <div className="mt-4"><p className="text-sm text-slate-300">Parts per billion</p><p className="break-all text-3xl font-semibold tracking-tight sm:text-4xl">{formatMoleValue(ppmPpbResult.ppb ?? 0, "ppb")} <span className="text-lg text-slate-300">ppb</span></p></div>
                    </>
                  ) : (
                    <>
                      <div className="mt-3"><p className="text-sm text-slate-300">Mass concentration</p><p className="break-all text-4xl font-bold tracking-tight sm:text-5xl">{formatMoleValue(ppmPpbResult.concentration_mg_l ?? 0, "mg/L")} <span className="text-lg text-slate-300">mg/L</span></p></div>
                      <p className="mt-3 text-sm text-slate-300">{formatMoleValue(ppmPpbResult.concentration_ug_l ?? 0, "ug/L")} Âµg/L</p>
                    </>
                  )}
                </div>
                <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
                  <h2 className="text-lg font-semibold text-slate-950">Calculation steps</h2>
                  <ol className="mt-4 space-y-3">{ppmPpbResult.calculation_steps.map((step, index) => (
                    <li key={index} className="flex gap-3 text-sm leading-6 text-slate-700"><span className="flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-teal-50 text-xs font-semibold text-teal-800">{index + 1}</span><span className="break-words">{step}</span></li>
                  ))}</ol>
                </div>
                <div className="rounded-xl border border-amber-200 bg-amber-50 p-5">
                  <h3 className="text-sm font-semibold text-amber-950">Scientific notes</h3>
                  <ul className="mt-2 list-disc space-y-1 pl-5 text-sm leading-6 text-amber-900">{ppmPpbResult.notes.map((note, index) => <li key={index}>{note}</li>)}</ul>
                </div>
              </>
            )}

            {moleFractionResult && (
              <>
                <div className="rounded-2xl bg-slate-900 p-7 text-white shadow-sm">
                  <p className="text-sm font-medium text-teal-200">Mole fractions Â· {moleFractionResult.components.length} components</p>
                  <p className="mt-2 text-sm text-slate-300">Total amount: {formatMoleValue(moleFractionResult.total_amount_mol, "mol")} mol</p>
                  <p className="mt-1 text-sm text-slate-300">Fraction sum: {moleFractionResult.fraction_sum.toPrecision(8)}</p>
                </div>
                <div className="overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-sm">
                  <div className="border-b border-slate-200 p-5"><h2 className="text-lg font-semibold text-slate-950">Component mole fractions</h2></div>
                  <div className="divide-y divide-slate-100">
                    {moleFractionResult.components.map((item) => (
                      <div key={item.name} className="flex items-center justify-between gap-4 p-4">
                        <div className="min-w-0"><p className="font-semibold text-slate-900">{item.name}</p><p className="text-xs text-slate-500">{formatMoleValue(item.amount_mol, "mol")} mol</p></div>
                        <p className="shrink-0 text-xl font-semibold tabular-nums text-teal-800">{item.mole_fraction.toFixed(8)}</p>
                      </div>
                    ))}
                  </div>
                  <p className="border-t border-slate-200 px-5 py-3 text-xs text-slate-500">Mole fractions are dimensionless; their sum should equal 1.</p>
                </div>
                <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
                  <h2 className="text-lg font-semibold text-slate-950">Calculation steps</h2>
                  <ol className="mt-4 space-y-3">{moleFractionResult.calculation_steps.map((step, index) => (
                    <li key={index} className="flex gap-3 text-sm leading-6 text-slate-700"><span className="flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-teal-50 text-xs font-semibold text-teal-800">{index + 1}</span><span className="break-words">{step}</span></li>
                  ))}</ol>
                </div>
                <div className="rounded-xl border border-amber-200 bg-amber-50 p-5">
                  <h3 className="text-sm font-semibold text-amber-950">Scientific notes</h3>
                  <ul className="mt-2 list-disc space-y-1 pl-5 text-sm leading-6 text-amber-900">{moleFractionResult.notes.map((note, index) => <li key={index}>{note}</li>)}</ul>
                </div>
              </>
            )}

            {percentageResult && (
              <>
                <div className="rounded-2xl bg-slate-900 p-7 text-white shadow-sm">
                  <p className="text-sm font-medium text-teal-200">Percentage concentration Â· {percentageResult.concentration_type.replace("_", "/")}</p>
                  <div className="mt-3 flex flex-wrap items-baseline gap-3">
                    <span className="break-all text-4xl font-bold tracking-tight sm:text-5xl">{formatMoleValue(percentageResult.percentage, "%")}</span>
                    <span className="text-lg text-slate-300">%</span>
                  </div>
                  <p className="mt-3 text-sm text-slate-300">{percentageResult.concentration_type === "w_w" ? "grams of solute per 100 g of solution" : percentageResult.concentration_type === "w_v" ? "grams of solute per 100 mL of solution" : "mL of solute per 100 mL of solution"}</p>
                </div>
                <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
                  <h2 className="text-lg font-semibold text-slate-950">Calculation steps</h2>
                  <ol className="mt-4 space-y-3">{percentageResult.calculation_steps.map((step, index) => (
                    <li key={index} className="flex gap-3 text-sm leading-6 text-slate-700"><span className="flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-teal-50 text-xs font-semibold text-teal-800">{index + 1}</span><span className="break-words">{step}</span></li>
                  ))}</ol>
                </div>
                <div className="rounded-xl border border-amber-200 bg-amber-50 p-5">
                  <h3 className="text-sm font-semibold text-amber-950">Scientific notes</h3>
                  <ul className="mt-2 list-disc space-y-1 pl-5 text-sm leading-6 text-amber-900">{percentageResult.notes.map((note, index) => <li key={index}>{note}</li>)}</ul>
                </div>
              </>
            )}

            {dilutionResult && (
              <>
                <div className="rounded-2xl bg-slate-900 p-7 text-white shadow-sm">
                  <p className="text-sm font-medium text-teal-200">Calculated {dilutionResult.solve_for.toUpperCase()}</p>
                  <div className="mt-3 flex flex-wrap items-baseline gap-3">
                    <span className="break-all text-4xl font-bold tracking-tight sm:text-5xl">{formatMoleValue(dilutionResult.solved_value, dilutionResult.solved_unit)}</span>
                    <span className="text-lg text-slate-300">{dilutionResult.solved_unit}</span>
                  </div>
                  <p className="mt-3 text-sm text-slate-300">Dilution factor: {formatMoleValue(dilutionResult.dilution_factor, "factor")}:1</p>
                  <p className="mt-2 text-sm text-slate-300">Solvent to add: {formatMoleValue(dilutionResult.solvent_volume_l / (dilutionVolumeUnit === "L" ? 1 : dilutionVolumeUnit === "mL" ? 1e-3 : 1e-6), dilutionVolumeUnit)} {dilutionVolumeUnit}</p>
                </div>
                <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
                  <h2 className="text-lg font-semibold text-slate-950">Calculation steps</h2>
                  <ol className="mt-4 space-y-3">{dilutionResult.calculation_steps.map((step, index) => (
                    <li key={index} className="flex gap-3 text-sm leading-6 text-slate-700"><span className="flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-teal-50 text-xs font-semibold text-teal-800">{index + 1}</span><span className="break-words">{step}</span></li>
                  ))}</ol>
                </div>
                <div className="rounded-xl border border-amber-200 bg-amber-50 p-5">
                  <h3 className="text-sm font-semibold text-amber-950">Assumptions and limitations</h3>
                  <ul className="mt-2 list-disc space-y-1 pl-5 text-sm leading-6 text-amber-900">{dilutionResult.notes.map((note, index) => <li key={index}>{note}</li>)}</ul>
                </div>
              </>
            )}
          </section>
        </div>
      </section>

      <footer className="border-t border-slate-200 bg-white">
        <div className="mx-auto flex max-w-7xl flex-col gap-2 px-6 py-6 text-xs text-slate-500 sm:flex-row sm:items-center sm:justify-between">
          <span>Â© ChemVerse Â· Transform Chemistry from Laboratory to Technology.</span>
          <span>Scientific calculations are shown with their assumptions and limitations.</span>
        </div>
      </footer>
    </main>
  );
}

