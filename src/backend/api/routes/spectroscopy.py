"""API endpoints for experimental spectroscopy file ingestion and analysis."""
from __future__ import annotations

from typing import Literal
from fastapi import APIRouter, File, HTTPException, UploadFile
from pydantic import BaseModel, Field

from src.modules.spectroscopy.processing import (
    save_upload, delete_upload, analyze_spectrum, beer_lambert_calibration,
)

router = APIRouter(prefix="/spectroscopy", tags=["Spectroscopy Studio"])

class AnalyzeRequest(BaseModel):
    file_id: str
    technique: Literal["uv_vis","ftir","raman","fluorescence","nmr"]
    x_column: str
    y_column: str
    signal_mode: Literal["absorbance","transmittance","intensity"] = "absorbance"
    baseline_correction: bool = False
    smoothing_window: int = Field(default=1, ge=1, le=101)
    peak_prominence: float = Field(default=0.0, ge=0)
    title: str = Field(default="", max_length=160)

class CompareItem(BaseModel):
    file_id: str
    x_column: str
    y_column: str
    title: str = ""

class CompareRequest(BaseModel):
    technique: Literal["uv_vis","ftir","raman","fluorescence","nmr"]
    spectra: list[CompareItem] = Field(min_length=2, max_length=8)
    signal_mode: Literal["absorbance","transmittance","intensity"] = "absorbance"

class CalibrationRequest(BaseModel):
    concentrations: list[float] = Field(min_length=2, max_length=100)
    absorbances: list[float] = Field(min_length=2, max_length=100)
    unknown_absorbance: float
    path_length_cm: float = Field(default=1.0, gt=0)

@router.post("/upload")
async def upload_spectral_file(file: UploadFile = File(...)):
    try:
        content = await file.read(20 * 1024 * 1024 + 1)
        result = save_upload(file.filename or "spectrum.csv", content)
        return result
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    finally:
        await file.close()

@router.delete("/files/{file_id}")
def delete_spectral_file(file_id: str):
    try:
        return delete_upload(file_id)
    except ValueError as exc:
        raise HTTPException(status_code=404 if "not found" in str(exc) else 422, detail=str(exc)) from exc


@router.post("/analyze")
def analyze_uploaded_spectrum(payload: AnalyzeRequest):
    try:
        return analyze_spectrum(**payload.model_dump())
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

@router.post("/compare")
def compare_uploaded_spectra(payload: CompareRequest):
    results = []
    try:
        for item in payload.spectra:
            results.append(analyze_spectrum(
                file_id=item.file_id, technique=payload.technique,
                x_column=item.x_column, y_column=item.y_column,
                signal_mode=payload.signal_mode, title=item.title,
            ))
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return {"spectra":results,"comparison_count":len(results),
            "note":"Spectra are processed independently; check x-axis units and acquisition conditions before direct comparison."}

@router.post("/beer-lambert")
def calibration_curve(payload: CalibrationRequest):
    try:
        return beer_lambert_calibration(**payload.model_dump())
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
