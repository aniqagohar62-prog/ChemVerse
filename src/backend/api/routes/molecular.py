"""RDKit-backed Molecular Studio API."""
from __future__ import annotations
from fastapi import APIRouter, File, HTTPException, UploadFile
from pydantic import BaseModel, Field
from src.modules.molecular_informatics.processing import (
    analyze_smiles, parse_structure_file, export_structure,
)

router = APIRouter(prefix="/molecular", tags=["Molecular Studio"])

class AnalyzeMoleculeRequest(BaseModel):
    smiles: str = Field(min_length=1, max_length=10000)
    include_all_descriptors: bool = True

class ExportMoleculeRequest(BaseModel):
    smiles: str = Field(min_length=1, max_length=10000)
    file_format: str = Field(default="sdf", pattern="^(sdf|mol)$")

@router.post("/analyze")
def analyze_molecule(payload: AnalyzeMoleculeRequest):
    try:
        return analyze_smiles(payload.smiles, payload.include_all_descriptors)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

@router.post("/upload")
async def upload_molecular_structure(file: UploadFile = File(...)):
    try:
        content = await file.read(20 * 1024 * 1024 + 1)
        return parse_structure_file(file.filename or "molecule.mol", content)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    finally:
        await file.close()

@router.post("/export")
def export_molecular_structure(payload: ExportMoleculeRequest):
    try:
        return export_structure(payload.smiles, payload.file_format)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
