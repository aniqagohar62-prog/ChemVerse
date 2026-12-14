"""Chemistry calculator API endpoints."""
from fastapi import APIRouter, HTTPException

from src.modules.chemistry_calculators.molecular_weight import (
    FormulaParseError,
    calculate_molecular_weight,
)
from src.modules.chemistry_calculators.mole_calculator import calculate_mole_conversion
from src.modules.chemistry_calculators.molarity_calculator import calculate_molarity
from src.modules.chemistry_calculators.molality_calculator import calculate_molality
from src.modules.chemistry_calculators.normality_calculator import calculate_normality
from src.modules.chemistry_calculators.percentage_concentration import calculate_percentage_concentration
from src.modules.chemistry_calculators.mole_fraction import MoleFractionComponent, calculate_mole_fractions
from src.modules.chemistry_calculators.ppm_ppb_calculator import calculate_ppm_ppb
from src.modules.chemistry_calculators.mass_concentration import calculate_mass_concentration
from src.modules.chemistry_calculators.solution_preparation import calculate_solution_preparation
from src.modules.chemistry_calculators.dilution_calculator import DilutionInputError, calculate_dilution
from src.modules.chemistry_calculators.buffer_preparation import BufferPreparationError, calculate_buffer_preparation
from src.modules.chemistry_calculators.stoichiometry_reagents import StoichiometryInputError, ReactantAmount, calculate_limiting_reagent, calculate_excess_reagent
from src.modules.chemistry_calculators.stoichiometry_yield import calculate_theoretical_yield, calculate_percentage_yield
from src.modules.chemistry_calculators.stoichiometry_mass import calculate_mass_to_mass_stoichiometry
from src.modules.chemistry_calculators.equation_balancing import balance_chemical_equation
from src.modules.chemistry_calculators.titration_calculators import (
    TitrationInputError, calculate_acid_base_titration, calculate_titration_molarity,
    calculate_titration_normality, calculate_equivalent_weight, calculate_titration_endpoint_analysis,
    calculate_unknown_titration_concentration, calculate_titration_curve,
)
from src.modules.chemistry_calculators.acid_base_calculator import (
    AcidBaseInputError, calculate_ph, calculate_poh, calculate_hydrogen_ion_concentration, calculate_hydroxide_ion_concentration, calculate_strong_acid_base, calculate_weak_acid_base,
)

from ..schemas.molecular_weight import MolecularWeightRequest, MolecularWeightResponse
from ..schemas.mole_calculator import MoleCalculatorRequest, MoleCalculatorResponse
from ..schemas.molarity_calculator import MolarityRequest, MolarityResponse
from ..schemas.molality_calculator import MolalityRequest, MolalityResponse
from ..schemas.normality_calculator import NormalityRequest, NormalityResponse
from ..schemas.percentage_concentration import PercentageConcentrationRequest, PercentageConcentrationResponse
from ..schemas.mole_fraction import MoleFractionRequest, MoleFractionResponse
from ..schemas.ppm_ppb_calculator import PpmPpbRequest, PpmPpbResponse
from ..schemas.mass_concentration import MassConcentrationRequest, MassConcentrationResponse
from ..schemas.solution_preparation import SolutionPreparationRequest, SolutionPreparationResponse
from ..schemas.dilution_calculator import DilutionRequest, DilutionResponse
from ..schemas.acid_base import AcidBaseRequest, AcidBaseResponse
from ..schemas.acid_base_advanced import StrongAcidBaseRequest, WeakAcidBaseRequest, AcidBaseAdvancedResponse
from ..schemas.ion_concentration import IonConcentrationRequest, IonConcentrationResponse
from ..schemas.buffer_preparation import BufferPreparationRequest, BufferPreparationResponse
from ..schemas.stoichiometry_reagents import ReagentStoichiometryRequest, ReagentStoichiometryResponse
from ..schemas.stoichiometry_yield import YieldRequest, YieldResponse, EquationBalanceRequest, EquationBalanceResponse
from ..schemas.stoichiometry_mass import MassToMassRequest, MassToMassResponse
from ..schemas.titration_calculators import (
    AcidBaseTitrationRequest, TitrationMolarityRequest, TitrationNormalityRequest,
    EquivalentWeightRequest, TitrationEndpointRequest, UnknownConcentrationRequest,
    TitrationCurveRequest, TitrationResponse,
)

router = APIRouter(prefix="/calculators", tags=["Chemistry calculators"])


def _run_reagent_stoichiometry(payload: ReagentStoichiometryRequest, mode: str) -> ReagentStoichiometryResponse:
    try:
        amounts = [ReactantAmount(formula=item.formula, quantity=item.quantity, unit=item.unit) for item in payload.reactant_amounts]
        calculator = calculate_limiting_reagent if mode == "limiting_reagent" else calculate_excess_reagent
        result = calculator(payload.equation, amounts)
    except StoichiometryInputError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return ReagentStoichiometryResponse(
        mode=result.mode, balanced_equation=result.balanced_equation,
        limiting_reagents=list(result.limiting_reagents), reaction_extent_mol=result.reaction_extent_mol,
        reactants=[item.__dict__ for item in result.reactants],
        products=[item.__dict__ for item in result.products],
        calculation_steps=list(result.calculation_steps), notes=list(result.notes),
    )


@router.post("/limiting-reagent", response_model=ReagentStoichiometryResponse, summary="Identify the limiting reagent and theoretical product amounts")
def limiting_reagent_calculator(payload: ReagentStoichiometryRequest) -> ReagentStoichiometryResponse:
    return _run_reagent_stoichiometry(payload, "limiting_reagent")


@router.post("/excess-reagent", response_model=ReagentStoichiometryResponse, summary="Calculate excess reactant remaining after reaction")
def excess_reagent_calculator(payload: ReagentStoichiometryRequest) -> ReagentStoichiometryResponse:
    return _run_reagent_stoichiometry(payload, "excess_reagent")


def _run_yield(payload: YieldRequest, percentage: bool) -> YieldResponse:
    try:
        amounts = [ReactantAmount(formula=item.formula, quantity=item.quantity, unit=item.unit) for item in payload.reactant_amounts]
        if percentage:
            if payload.actual_quantity is None or payload.actual_unit is None:
                raise StoichiometryInputError("Percentage yield requires an actual product quantity and unit.")
            result = calculate_percentage_yield(payload.equation, amounts, payload.product_formula, payload.actual_quantity, payload.actual_unit)
        else:
            if payload.actual_quantity is not None or payload.actual_unit is not None:
                raise StoichiometryInputError("Theoretical yield does not accept an actual product quantity.")
            result = calculate_theoretical_yield(payload.equation, amounts, payload.product_formula)
    except StoichiometryInputError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return YieldResponse(
        mode=result.mode, balanced_equation=result.balanced_equation, product_formula=result.product_formula,
        limiting_reagents=list(result.limiting_reagents), reaction_extent_mol=result.reaction_extent_mol,
        theoretical_amount_mol=result.theoretical_amount_mol, theoretical_mass_g=result.theoretical_mass_g,
        molar_mass_g_mol=result.molar_mass_g_mol, actual_quantity=result.actual_quantity,
        actual_unit=result.actual_unit, actual_amount_mol=result.actual_amount_mol,
        percentage_yield=result.percentage_yield, calculation_steps=list(result.calculation_steps),
        notes=list(result.notes),
    )


@router.post("/theoretical-yield", response_model=YieldResponse, summary="Calculate the theoretical yield of a selected product")
def theoretical_yield_calculator(payload: YieldRequest) -> YieldResponse:
    return _run_yield(payload, False)


@router.post("/percentage-yield", response_model=YieldResponse, summary="Calculate percentage yield from actual and theoretical product")
def percentage_yield_calculator(payload: YieldRequest) -> YieldResponse:
    return _run_yield(payload, True)


@router.post("/mass-to-mass", response_model=MassToMassResponse, summary="Calculate stoichiometric reactant and product masses from one known reactant mass")
def mass_to_mass_calculator(payload: MassToMassRequest) -> MassToMassResponse:
    try:
        result = calculate_mass_to_mass_stoichiometry(
            equation=payload.equation,
            basis_reactant=payload.basis_reactant,
            input_mass=payload.input_mass,
            input_mass_unit=payload.input_mass_unit,
        )
    except StoichiometryInputError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return MassToMassResponse(
        balanced_equation=result.balanced_equation,
        basis_reactant=result.basis_reactant,
        input_mass=result.input_mass,
        input_mass_unit=result.input_mass_unit,
        input_mass_g=result.input_mass_g,
        input_amount_mol=result.input_amount_mol,
        reaction_extent_mol=result.reaction_extent_mol,
        reactants=[item.__dict__ for item in result.reactants],
        products=[item.__dict__ for item in result.products],
        calculation_steps=list(result.calculation_steps),
        notes=list(result.notes),
    )


@router.post("/balance-equation", response_model=EquationBalanceResponse, summary="Balance a neutral chemical equation using exact integer coefficients")
def balance_equation_calculator(payload: EquationBalanceRequest) -> EquationBalanceResponse:
    try:
        result = balance_chemical_equation(payload.equation)
    except StoichiometryInputError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return EquationBalanceResponse(**result)


def _titration_response(result: dict) -> TitrationResponse:
    return TitrationResponse(
        result={key: value for key, value in result.items() if key not in ("calculation_steps", "notes")},
        calculation_steps=result["calculation_steps"],
        notes=result["notes"],
    )


@router.post("/titration/acid-base", response_model=TitrationResponse, summary="Calculate acid-base titration equivalence and reagent status")
def acid_base_titration_calculator(payload: AcidBaseTitrationRequest) -> TitrationResponse:
    try:
        result = calculate_acid_base_titration(**payload.model_dump())
    except (TitrationInputError, ValueError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return _titration_response(result)


@router.post("/titration/molarity", response_model=TitrationResponse, summary="Determine molarity from amount of solute and solution volume")
def titration_molarity_calculator(payload: TitrationMolarityRequest) -> TitrationResponse:
    try:
        result = calculate_titration_molarity(**payload.model_dump())
    except (TitrationInputError, ValueError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return _titration_response(result)


@router.post("/titration/normality", response_model=TitrationResponse, summary="Determine normality from molarity and reaction-specific n-factor")
def titration_normality_calculator(payload: TitrationNormalityRequest) -> TitrationResponse:
    try:
        result = calculate_titration_normality(**payload.model_dump())
    except (TitrationInputError, ValueError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return _titration_response(result)


@router.post("/titration/equivalent-weight", response_model=TitrationResponse, summary="Calculate equivalent weight from molar mass and n-factor")
def equivalent_weight_calculator(payload: EquivalentWeightRequest) -> TitrationResponse:
    try:
        result = calculate_equivalent_weight(**payload.model_dump())
    except (TitrationInputError, ValueError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return _titration_response(result)


@router.post("/titration/endpoint-analysis", response_model=TitrationResponse, summary="Compare observed titration endpoint with theoretical equivalence")
def titration_endpoint_analysis_calculator(payload: TitrationEndpointRequest) -> TitrationResponse:
    try:
        result = calculate_titration_endpoint_analysis(**payload.model_dump())
    except (TitrationInputError, ValueError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return _titration_response(result)


@router.post("/titration/unknown-concentration", response_model=TitrationResponse, summary="Determine unknown analyte concentration from titration equivalence data")
def unknown_titration_concentration_calculator(payload: UnknownConcentrationRequest) -> TitrationResponse:
    try:
        result = calculate_unknown_titration_concentration(**payload.model_dump())
    except (TitrationInputError, ValueError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return _titration_response(result)


@router.post("/titration/curve", response_model=TitrationResponse, summary="Generate a theoretical acid-base titration curve")
def titration_curve_calculator(payload: TitrationCurveRequest) -> TitrationResponse:
    try:
        result = calculate_titration_curve(**payload.model_dump())
    except (TitrationInputError, ValueError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return _titration_response(result)


@router.post("/buffer-preparation", response_model=BufferPreparationResponse, summary="Calculate conjugate-pair buffer composition and preparation quantities")
def buffer_preparation_calculator(payload: BufferPreparationRequest) -> BufferPreparationResponse:
    try:
        result = calculate_buffer_preparation(
            buffer_type=payload.buffer_type, target_ph=payload.target_ph, pka=payload.pka,
            total_concentration=payload.total_concentration,
            concentration_unit=payload.concentration_unit, final_volume=payload.final_volume,
            volume_unit=payload.volume_unit, acid_form_molar_mass=payload.acid_form_molar_mass,
            base_form_molar_mass=payload.base_form_molar_mass,
        )
    except BufferPreparationError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return BufferPreparationResponse(
        buffer_type=result.buffer_type, target_ph=result.target_ph, pka=result.pka,
        total_concentration_mol_l=result.total_concentration_mol_l,
        final_volume_l=result.final_volume_l, conjugate_pair_ratio=result.conjugate_pair_ratio,
        acid_form_concentration_mol_l=result.acid_form_concentration_mol_l,
        base_form_concentration_mol_l=result.base_form_concentration_mol_l,
        acid_form_amount_mol=result.acid_form_amount_mol,
        base_form_amount_mol=result.base_form_amount_mol,
        acid_form_molar_mass_g_mol=result.acid_form_molar_mass_g_mol,
        base_form_molar_mass_g_mol=result.base_form_molar_mass_g_mol,
        acid_form_mass_g=result.acid_form_mass_g, base_form_mass_g=result.base_form_mass_g,
        calculation_steps=list(result.calculation_steps),
        preparation_instructions=list(result.preparation_instructions), notes=list(result.notes),
    )


@router.post("/strong-acid-base", response_model=AcidBaseAdvancedResponse, summary="Calculate pH or pOH for a strong acid or base")
def strong_acid_base_calculator(payload: StrongAcidBaseRequest) -> AcidBaseAdvancedResponse:
    try:
        result = calculate_strong_acid_base(
            kind=payload.kind, concentration=payload.concentration, unit=payload.unit,
            equivalents_per_formula_unit=payload.equivalents_per_formula_unit,
        )
    except AcidBaseInputError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return AcidBaseAdvancedResponse(
        kind=result.kind, analytical_concentration_mol_l=result.concentration_mol_l,
        equivalents_per_formula_unit=result.equivalents_per_formula_unit,
        ion_concentration_mol_l=result.ion_concentration_mol_l,
        calculated_value=result.calculated_value,
        calculated_label="pH" if result.kind == "strong_acid" else "pOH",
        calculation_steps=list(result.calculation_steps), notes=list(result.notes),
    )


@router.post("/weak-acid-base", response_model=AcidBaseAdvancedResponse, summary="Calculate monoprotic weak acid/base equilibrium")
def weak_acid_base_calculator(payload: WeakAcidBaseRequest) -> AcidBaseAdvancedResponse:
    try:
        result = calculate_weak_acid_base(
            kind=payload.kind, concentration=payload.concentration,
            equilibrium_constant=payload.equilibrium_constant, unit=payload.unit,
        )
    except AcidBaseInputError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return AcidBaseAdvancedResponse(
        kind=result.kind, analytical_concentration_mol_l=result.analytical_concentration_mol_l,
        equilibrium_constant=result.equilibrium_constant,
        ion_concentration_mol_l=result.ion_concentration_mol_l,
        undissociated_concentration_mol_l=result.undissociated_concentration_mol_l,
        calculated_value=result.calculated_value,
        calculated_label="pH" if result.kind == "weak_acid" else "pOH",
        dissociation_fraction=result.dissociation_fraction,
        calculation_steps=list(result.calculation_steps), notes=list(result.notes),
    )


@router.post("/ph", response_model=AcidBaseResponse, summary="Calculate pH from hydrogen-ion concentration")
def ph_calculator(payload: AcidBaseRequest) -> AcidBaseResponse:
    try:
        result = calculate_ph(hydrogen_ion_concentration=payload.concentration, unit=payload.unit)
    except AcidBaseInputError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return AcidBaseResponse(
        kind=result.kind, input_concentration=result.input_concentration,
        input_unit=result.input_unit, ion_concentration_mol_l=result.ion_concentration_mol_l,
        calculated_value=result.calculated_value,
        calculation_steps=list(result.calculation_steps), notes=list(result.notes),
    )


@router.post("/poh", response_model=AcidBaseResponse, summary="Calculate pOH from hydroxide-ion concentration")
def poh_calculator(payload: AcidBaseRequest) -> AcidBaseResponse:
    try:
        result = calculate_poh(hydroxide_ion_concentration=payload.concentration, unit=payload.unit)
    except AcidBaseInputError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return AcidBaseResponse(
        kind=result.kind, input_concentration=result.input_concentration,
        input_unit=result.input_unit, ion_concentration_mol_l=result.ion_concentration_mol_l,
        calculated_value=result.calculated_value,
        calculation_steps=list(result.calculation_steps), notes=list(result.notes),
    )


@router.post("/hydrogen-ion-concentration", response_model=IonConcentrationResponse, summary="Estimate hydrogen-ion concentration from pH")
def hydrogen_ion_concentration_calculator(payload: IonConcentrationRequest) -> IonConcentrationResponse:
    try:
        result = calculate_hydrogen_ion_concentration(ph=payload.value)
    except AcidBaseInputError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return IonConcentrationResponse(
        kind=result.kind, input_value=result.input_value, calculated_value=result.calculated_value,
        concentration_mol_l=result.concentration_mol_l,
        concentration_mmol_l=result.concentration_mmol_l,
        concentration_umol_l=result.concentration_umol_l,
        concentration_nmol_l=result.concentration_nmol_l,
        calculation_steps=list(result.calculation_steps), notes=list(result.notes),
    )


@router.post("/hydroxide-ion-concentration", response_model=IonConcentrationResponse, summary="Estimate hydroxide-ion concentration from pOH")
def hydroxide_ion_concentration_calculator(payload: IonConcentrationRequest) -> IonConcentrationResponse:
    try:
        result = calculate_hydroxide_ion_concentration(poh=payload.value)
    except AcidBaseInputError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return IonConcentrationResponse(
        kind=result.kind, input_value=result.input_value, calculated_value=result.calculated_value,
        concentration_mol_l=result.concentration_mol_l,
        concentration_mmol_l=result.concentration_mmol_l,
        concentration_umol_l=result.concentration_umol_l,
        concentration_nmol_l=result.concentration_nmol_l,
        calculation_steps=list(result.calculation_steps), notes=list(result.notes),
    )


@router.post("/molecular-weight", response_model=MolecularWeightResponse, summary="Calculate molecular weight / molar mass")
def molecular_weight(payload: MolecularWeightRequest) -> MolecularWeightResponse:
    try:
        result = calculate_molecular_weight(payload.formula)
    except FormulaParseError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return MolecularWeightResponse(
        formula=result.formula, element_counts=result.element_counts,
        atomic_weight_contributions=result.atomic_weight_contributions,
        molar_mass_g_mol=result.molar_mass_g_mol, unit=result.unit,
        calculation_steps=list(result.calculation_steps),
        atomic_weight_source=result.atomic_weight_source, notes=list(result.notes),
    )


@router.post("/moles", response_model=MoleCalculatorResponse, summary="Convert between mass, amount of substance, and particle count")
def mole_calculator(payload: MoleCalculatorRequest) -> MoleCalculatorResponse:
    try:
        result = calculate_mole_conversion(
            mode=payload.mode, quantity=payload.quantity, unit=payload.unit, formula=payload.formula,
        )
    except FormulaParseError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return MoleCalculatorResponse(
        mode=result.mode, formula=result.formula, input_quantity=result.input_quantity,
        input_unit=result.input_unit, result_quantity=result.result_quantity,
        result_unit=result.result_unit, molar_mass_g_mol=result.molar_mass_g_mol,
        calculation_steps=list(result.calculation_steps), constant_source=result.constant_source,
        notes=list(result.notes),
    )


@router.post("/molarity", response_model=MolarityResponse, summary="Calculate solution molarity")
def molarity_calculator(payload: MolarityRequest) -> MolarityResponse:
    try:
        result = calculate_molarity(
            basis=payload.basis, quantity=payload.quantity, unit=payload.unit,
            volume=payload.volume, volume_unit=payload.volume_unit, formula=payload.formula,
        )
    except FormulaParseError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return MolarityResponse(
        basis=result.basis, formula=result.formula, input_quantity=result.input_quantity,
        input_unit=result.input_unit, volume=result.volume, volume_unit=result.volume_unit,
        amount_mol=result.amount_mol, concentration_mol_l=result.concentration_mol_l,
        concentration_mmol_l=result.concentration_mmol_l,
        molar_mass_g_mol=result.molar_mass_g_mol,
        calculation_steps=list(result.calculation_steps), source=result.source,
        notes=list(result.notes),
    )


@router.post("/molality", response_model=MolalityResponse, summary="Calculate solution molality")
def molality_calculator(payload: MolalityRequest) -> MolalityResponse:
    try:
        result = calculate_molality(
            basis=payload.basis, quantity=payload.quantity, unit=payload.unit,
            solvent_mass=payload.solvent_mass,
            solvent_mass_unit=payload.solvent_mass_unit,
            formula=payload.formula,
        )
    except FormulaParseError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return MolalityResponse(
        basis=result.basis, formula=result.formula,
        input_quantity=result.input_quantity, input_unit=result.input_unit,
        solvent_mass=result.solvent_mass, solvent_mass_unit=result.solvent_mass_unit,
        amount_mol=result.amount_mol, molality_mol_kg=result.molality_mol_kg,
        molality_mmol_kg=result.molality_mmol_kg,
        molar_mass_g_mol=result.molar_mass_g_mol,
        calculation_steps=list(result.calculation_steps), source=result.source,
        notes=list(result.notes),
    )


@router.post("/mass-concentration", response_model=MassConcentrationResponse, summary="Calculate mass concentration from solute mass and final solution volume")
def mass_concentration_calculator(payload: MassConcentrationRequest) -> MassConcentrationResponse:
    try:
        result = calculate_mass_concentration(
            solute_mass=payload.solute_mass,
            solute_mass_unit=payload.solute_mass_unit,
            solution_volume=payload.solution_volume,
            solution_volume_unit=payload.solution_volume_unit,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return MassConcentrationResponse(
        solute_mass=result.solute_mass,
        solute_mass_unit=result.solute_mass_unit,
        solution_volume=result.solution_volume,
        solution_volume_unit=result.solution_volume_unit,
        solute_mass_g=result.solute_mass_g,
        solution_volume_l=result.solution_volume_l,
        concentration_g_l=result.concentration_g_l,
        concentration_mg_l=result.concentration_mg_l,
        concentration_ug_l=result.concentration_ug_l,
        concentration_kg_m3=result.concentration_kg_m3,
        concentration_mg_ml=result.concentration_mg_ml,
        concentration_ug_ml=result.concentration_ug_ml,
        concentration_g_ml=result.concentration_g_ml,
        calculation_steps=list(result.calculation_steps),
        notes=list(result.notes),
    )


@router.post("/solution-preparation", response_model=SolutionPreparationResponse, summary="Calculate solute mass or stock aliquot for solution preparation")
def solution_preparation_calculator(payload: SolutionPreparationRequest) -> SolutionPreparationResponse:
    try:
        result = calculate_solution_preparation(
            mode=payload.mode,
            target_concentration=payload.target_concentration,
            target_concentration_unit=payload.target_concentration_unit,
            final_volume=payload.final_volume,
            final_volume_unit=payload.final_volume_unit,
            formula=payload.formula,
            stock_concentration=payload.stock_concentration,
            stock_concentration_unit=payload.stock_concentration_unit,
        )
    except FormulaParseError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return SolutionPreparationResponse(
        mode=result.mode,
        formula=result.formula,
        target_concentration=result.target_concentration,
        target_concentration_unit=result.target_concentration_unit,
        final_volume=result.final_volume,
        final_volume_unit=result.final_volume_unit,
        target_concentration_mol_l=result.target_concentration_mol_l,
        final_volume_l=result.final_volume_l,
        required_amount_mol=result.required_amount_mol,
        molar_mass_g_mol=result.molar_mass_g_mol,
        required_mass_g=result.required_mass_g,
        stock_concentration=result.stock_concentration,
        stock_concentration_unit=result.stock_concentration_unit,
        stock_concentration_mol_l=result.stock_concentration_mol_l,
        stock_aliquot_l=result.stock_aliquot_l,
        stock_aliquot_ml=result.stock_aliquot_ml,
        estimated_diluent_volume_l=result.estimated_diluent_volume_l,
        calculation_steps=list(result.calculation_steps),
        notes=list(result.notes),
    )


@router.post("/dilution", response_model=DilutionResponse, summary="Solve a dilution using C1V1 = C2V2")
def dilution_calculator(payload: DilutionRequest) -> DilutionResponse:
    try:
        result = calculate_dilution(
            solve_for=payload.solve_for,
            c1=payload.c1,
            v1=payload.v1,
            c2=payload.c2,
            v2=payload.v2,
            concentration_unit=payload.concentration_unit,
            volume_unit=payload.volume_unit,
        )
    except DilutionInputError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return DilutionResponse(
        solve_for=result.solve_for,
        solved_value=result.solved_value,
        solved_unit=result.solved_unit,
        c1_mol_l=result.c1_mol_l,
        v1_l=result.v1_l,
        c2_mol_l=result.c2_mol_l,
        v2_l=result.v2_l,
        dilution_factor=result.dilution_factor,
        solvent_volume_l=result.solvent_volume_l,
        calculation_steps=list(result.calculation_steps),
        notes=list(result.notes),
    )


@router.post("/normality", response_model=NormalityResponse, summary="Calculate normality using a manually supplied reaction n-factor")
def normality_calculator(payload: NormalityRequest) -> NormalityResponse:
    try:
        result = calculate_normality(
            basis=payload.basis, quantity=payload.quantity, unit=payload.unit,
            n_factor=payload.n_factor, volume=payload.volume,
            volume_unit=payload.volume_unit, formula=payload.formula,
        )
    except FormulaParseError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return NormalityResponse(
        basis=result.basis, formula=result.formula,
        input_quantity=result.input_quantity, input_unit=result.input_unit,
        amount_mol=result.amount_mol, n_factor=result.n_factor,
        volume=result.volume, volume_unit=result.volume_unit,
        molar_mass_g_mol=result.molar_mass_g_mol,
        molarity_mol_l=result.molarity_mol_l,
        normality_eq_l=result.normality_eq_l,
        normality_meq_l=result.normality_meq_l,
        calculation_steps=list(result.calculation_steps),
        source=result.source, notes=list(result.notes),
    )


@router.post("/percentage-concentration", response_model=PercentageConcentrationResponse, summary="Calculate percentage concentration as w/w, w/v, or v/v")
def percentage_concentration_calculator(payload: PercentageConcentrationRequest) -> PercentageConcentrationResponse:
    try:
        result = calculate_percentage_concentration(
            concentration_type=payload.concentration_type,
            solute_quantity=payload.solute_quantity,
            solute_unit=payload.solute_unit,
            solution_quantity=payload.solution_quantity,
            solution_unit=payload.solution_unit,
        )
    except FormulaParseError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return PercentageConcentrationResponse(
        concentration_type=result.concentration_type,
        percentage=result.percentage,
        solute_quantity=result.solute_quantity,
        solute_unit=result.solute_unit,
        solution_quantity=result.solution_quantity,
        solution_unit=result.solution_unit,
        solute_normalized=result.solute_normalized,
        solution_normalized=result.solution_normalized,
        normalized_unit=result.normalized_unit,
        calculation_steps=list(result.calculation_steps),
        notes=list(result.notes),
    )


@router.post("/mole-fraction", response_model=MoleFractionResponse, summary="Calculate mole fractions for a multicomponent mixture")
def mole_fraction_calculator(payload: MoleFractionRequest) -> MoleFractionResponse:
    try:
        components = [
            MoleFractionComponent(name=item.name, amount=item.amount, unit=item.unit)
            for item in payload.components
        ]
        result = calculate_mole_fractions(components)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return MoleFractionResponse(
        components=[
            {
                "name": item.name,
                "input_amount": item.input_amount,
                "input_unit": item.input_unit,
                "amount_mol": item.amount_mol,
                "mole_fraction": item.mole_fraction,
            }
            for item in result.components
        ],
        total_amount_mol=result.total_amount_mol,
        fraction_sum=result.fraction_sum,
        calculation_steps=list(result.calculation_steps),
        notes=list(result.notes),
    )


@router.post("/ppm-ppb", response_model=PpmPpbResponse, summary="Calculate ppm/ppb on an explicit mass basis or mass concentration")
def ppm_ppb_calculator(payload: PpmPpbRequest) -> PpmPpbResponse:
    try:
        result = calculate_ppm_ppb(
            basis=payload.basis,
            solute_mass=payload.solute_mass,
            solute_mass_unit=payload.solute_mass_unit,
            sample_quantity=payload.sample_quantity,
            sample_unit=payload.sample_unit,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return PpmPpbResponse(
        basis=result.basis,
        solute_mass=result.solute_mass,
        solute_mass_unit=result.solute_mass_unit,
        sample_quantity=result.sample_quantity,
        sample_unit=result.sample_unit,
        solute_mass_mg=result.solute_mass_mg,
        sample_normalized=result.sample_normalized,
        normalized_sample_unit=result.normalized_sample_unit,
        ppm=result.ppm,
        ppb=result.ppb,
        concentration_mg_l=result.concentration_mg_l,
        concentration_ug_l=result.concentration_ug_l,
        calculation_steps=list(result.calculation_steps),
        notes=list(result.notes),
    )
