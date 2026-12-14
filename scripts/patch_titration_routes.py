from pathlib import Path
p = Path(r"C:\Desktop\ChemVerse\src\backend\api\routes\calculators.py")
s = p.read_text(encoding="utf-8-sig")
s = s.replace(
    "from src.modules.chemistry_calculators.acid_base_calculator import (",
    "from src.modules.chemistry_calculators.titration_calculators import (\n    TitrationInputError, calculate_acid_base_titration, calculate_titration_molarity,\n    calculate_titration_normality, calculate_equivalent_weight, calculate_titration_endpoint_analysis,\n    calculate_unknown_titration_concentration, calculate_titration_curve,\n)\nfrom src.modules.chemistry_calculators.acid_base_calculator import ("
)
s = s.replace(
    "from ..schemas.stoichiometry_mass import MassToMassRequest, MassToMassResponse",
    "from ..schemas.stoichiometry_mass import MassToMassRequest, MassToMassResponse\nfrom ..schemas.titration_calculators import (\n    AcidBaseTitrationRequest, TitrationMolarityRequest, TitrationNormalityRequest,\n    EquivalentWeightRequest, TitrationEndpointRequest, UnknownConcentrationRequest,\n    TitrationCurveRequest, TitrationResponse,\n)"
)
anchor = '@router.post("/buffer-preparation", response_model=BufferPreparationResponse'
block = '''def _titration_response(result: dict) -> TitrationResponse:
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


'''
if "def acid_base_titration_calculator" not in s:
    if anchor not in s:
        raise SystemExit("Could not find titration route insertion point.")
    s = s.replace(anchor, block + anchor)
p.write_text(s, encoding="utf-8")
print("Added seven titration API endpoints and schemas/domain imports.")
