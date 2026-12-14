"""Computational Chemistry Studio API."""
from __future__ import annotations
import base64, io, zipfile
from pathlib import Path
from typing import Literal
from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from pydantic import BaseModel, Field
from src.modules.nlo_gjf_generator.service import (
    generate_one, generate_batch, parse_gaussian_log, FUNCTIONALS, BASIS_SETS, OBJECTIVES, MAX_FILE
)

router=APIRouter(prefix="/computational",tags=["Computational Chemistry Studio"])

class GenerateRequest(BaseModel):
    smiles:str=Field(min_length=1,max_length=10000)
    filename:str=Field(default="molecule_001",min_length=1,max_length=120)
    functional:str
    basis_set:str
    objective:str
    memory:str="8GB"
    processors:int=Field(default=8,ge=1,le=256)
    charge:int=0
    multiplicity:int=Field(default=1,ge=1,le=20)
    frequency:float|None=None
    title:str=Field(default="Computational Chemistry Calculation",min_length=1,max_length=160)
    extra_keywords:str=Field(default="",max_length=500)

class BatchSettings(BaseModel):
    functional:str
    basis_set:str
    objective:str
    memory:str="8GB"
    processors:int=Field(default=8,ge=1,le=256)
    charge:int=0
    multiplicity:int=Field(default=1,ge=1,le=20)
    frequency:float|None=None
    title:str=Field(default="Batch Gaussian Calculation",min_length=1,max_length=160)
    extra_keywords:str=Field(default="",max_length=500)

@router.get("/settings")
def computational_settings():
    return {"functionals":FUNCTIONALS,"basis_sets":BASIS_SETS,"objectives":OBJECTIVES,
      "resources":{"memory":["2GB","4GB","8GB","16GB","32GB"],"processors":[2,4,8,12,16]},
      "notes":["Gaussian input generation only; Gaussian is required to execute .gjf files.",
       "Generated coordinates are RDKit force-field geometries, not DFT-optimized structures."]}

@router.post("/generate")
def generate_gaussian(payload:GenerateRequest):
    try:
        data=generate_one(**payload.model_dump())
        return {**{k:v for k,v in data.items() if k!="content"},
          "content_base64":base64.b64encode(data["content"].encode()).decode()}
    except (ValueError,RuntimeError) as exc: raise HTTPException(422,detail=str(exc)) from exc

@router.post("/batch")
async def generate_gaussian_batch(file:UploadFile=File(...),settings:str=Form(...)):
    import json
    try:
        raw=await file.read(25*1024*1024+1)
        if len(raw)>25*1024*1024: raise ValueError("Batch upload exceeds 25 MB.")
        cfg=BatchSettings.model_validate_json(settings)
        result=generate_batch(file.filename or "batch.csv",raw,cfg.model_dump())
        return result
    except ValueError as exc: raise HTTPException(422,detail=str(exc)) from exc
    finally: await file.close()

@router.post("/logs/parse")
async def parse_single_log(file:UploadFile=File(...)):
    try:
        content=await file.read(MAX_FILE+1)
        return parse_gaussian_log(file.filename or "gaussian.log",content)
    except ValueError as exc: raise HTTPException(422,detail=str(exc)) from exc
    finally: await file.close()

@router.post("/logs/batch")
async def parse_log_archive(file:UploadFile=File(...)):
    try:
        content=await file.read(MAX_FILE+1)
        if len(content)>MAX_FILE: raise ValueError("ZIP upload exceeds 25 MB.")
        if not (file.filename or "").lower().endswith(".zip"): raise ValueError("Upload a ZIP archive containing .log or .out files.")
        results=[]
        with zipfile.ZipFile(io.BytesIO(content)) as archive:
            members=[m for m in archive.infolist() if not m.is_dir() and Path(m.filename).suffix.lower() in {".log",".out"}]
            if not members: raise ValueError("No .log or .out files were found in the ZIP archive.")
            if len(members)>50: raise ValueError("A maximum of 50 Gaussian log files can be parsed per ZIP.")
            for member in members:
                if member.file_size>MAX_FILE: results.append({"filename":Path(member.filename).name,"error":"File exceeds 25 MB."}); continue
                try: results.append(parse_gaussian_log(member.filename,archive.read(member)))
                except Exception as exc: results.append({"filename":Path(member.filename).name,"error":str(exc)})
        return {"files":results,"file_count":len(results),"normal_termination_count":sum(1 for x in results if x.get("termination",{}).get("normal"))}
    except (ValueError,zipfile.BadZipFile) as exc: raise HTTPException(422,detail=str(exc)) from exc
    finally: await file.close()

@router.post("/cube/inspect")
async def inspect_cube(file:UploadFile=File(...)):
    try:
        content=await file.read(MAX_FILE+1)
        if len(content)>MAX_FILE: raise ValueError("Cube file exceeds 25 MB.")
        if not (file.filename or "").lower().endswith(".cube"): raise ValueError("Upload a Gaussian .cube file.")
        lines=content.decode("utf-8",errors="replace").splitlines()
        if len(lines)<6: raise ValueError("Cube file is incomplete.")
        try:
            origin=[float(x.replace("D","E")) for x in lines[2].split()[1:4]]
            grid=[]
            for line in lines[3:6]:
                vals=line.split(); grid.append({"points":int(vals[0]),"axis_vector":[float(x.replace("D","E")) for x in vals[1:4]]})
            atoms=int(lines[2].split()[0])
            atom_rows=[]
            for line in lines[6:6+abs(atoms)]:
                vals=line.split()
                if len(vals)>=5: atom_rows.append({"atomic_number":int(float(vals[0])),"charge":float(vals[1]),"xyz":[float(x) for x in vals[2:5]]})
        except Exception as exc: raise ValueError(f"Invalid Gaussian cube header: {exc}") from exc
        return {"filename":Path(file.filename).name,"comments":lines[:2],"origin":origin,"grid":grid,
         "atom_count":abs(atoms),"atoms":atom_rows,"negative_atom_count":atoms<0,
         "data_lines":max(0,len(lines)-6-abs(atoms)),
         "visualization_status":"Cube header and volumetric grid metadata validated. Isosurface rendering is a subsequent viewer integration step; this endpoint does not fabricate an orbital surface.",
         "note":"Cube files may contain electron density, molecular orbitals or electrostatic potential. Confirm cube provenance and orbital index from the calculation that generated it."}
    except ValueError as exc: raise HTTPException(422,detail=str(exc)) from exc
    finally: await file.close()
