"""Validated Gaussian input generation; returns content without writing to disk."""
from __future__ import annotations
import math
import re
from .settings import configure_calculation, validate_settings

def validate_resources(memory: str, processors: int) -> None:
    if not isinstance(memory,str) or not re.fullmatch(r"\d+(?:MB|GB)",memory.upper()):
        raise ValueError("Memory must look like 1200MB or 8GB.")
    if isinstance(processors,bool) or not isinstance(processors,int) or not 1 <= processors <= 256:
        raise ValueError("Processors must be an integer from 1 to 256.")

def validate_coordinates(coordinates: str) -> list[str]:
    if not isinstance(coordinates,str) or not coordinates.strip():
        raise ValueError("Molecular coordinates are missing.")
    rows=[]
    for line_no,line in enumerate(coordinates.splitlines(),1):
        parts=line.split()
        if len(parts)!=4:
            raise ValueError(f"Coordinate line {line_no} must contain element, x, y and z.")
        if not re.fullmatch(r"[A-Z][a-z]?",parts[0]):
            raise ValueError(f"Invalid element symbol on coordinate line {line_no}.")
        try: xyz=[float(v) for v in parts[1:]]
        except ValueError as exc: raise ValueError(f"Invalid numeric coordinate on line {line_no}.") from exc
        if not all(math.isfinite(v) for v in xyz):
            raise ValueError(f"Non-finite coordinate on line {line_no}.")
        rows.append(f"{parts[0]:<3} {xyz[0]:>15.8f} {xyz[1]:>15.8f} {xyz[2]:>15.8f}")
    if not rows: raise ValueError("No valid Cartesian coordinates were supplied.")
    return rows

def generate_gaussian_input(coordinates, filename, functional, basis_set, objective,
    memory="8GB", processors=8, charge=0, multiplicity=1, frequency=None,
    title="Computational Chemistry Calculation", extra_keywords=""):
    validate_settings(functional,basis_set,objective)
    validate_resources(memory,processors)
    rows=validate_coordinates(coordinates)
    if not isinstance(filename,str) or not filename.strip(): raise ValueError("Please provide an output filename.")
    safe=re.sub(r"[^A-Za-z0-9_-]","_",filename.strip())
    if not safe: raise ValueError("Output filename must contain letters or numbers.")
    if isinstance(charge,bool) or not isinstance(charge,int): raise ValueError("Charge must be an integer.")
    if isinstance(multiplicity,bool) or not isinstance(multiplicity,int) or multiplicity<1: raise ValueError("Multiplicity must be a positive integer.")
    if multiplicity>len(rows)+1: raise ValueError("Multiplicity is inconsistent with the number of atoms; verify charge and spin state.")
    config=configure_calculation(objective,frequency)
    if not isinstance(title,str) or not title.strip(): raise ValueError("Job title cannot be empty.")
    if not isinstance(extra_keywords,str) or len(extra_keywords)>500: raise ValueError("Additional Gaussian keywords are limited to 500 characters.")
    if any(x in extra_keywords for x in ("\n","\r","--Link1--","%")): raise ValueError("Additional keywords must be a single route-line fragment.")
    if re.search(r"[<>|;&]",extra_keywords): raise ValueError("Additional keywords contain unsupported route-line characters.")
    # Avoid duplicate control of essential settings by appending only user-supplied options.
    keywords=extra_keywords.strip()
    route_extra=(" "+keywords) if keywords else ""
    checkpoint=f"{safe}.chk"
    resources=f"%nprocshared={processors}\n%mem={memory}\n%chk={checkpoint}\n"
    symmetry=" NoSymm" if config.get("no_symmetry") else ""
    if not config["optimize_first"]:
        route=f"#p {functional}/{basis_set} {config['keyword']}{symmetry}{route_extra}"
        content=f"{resources}{route}\n\n{title.strip()}\n\n{charge} {multiplicity}\n"+"\n".join(rows)+"\n"
    else:
        job1=f"{resources}#p {functional}/{basis_set} Opt{symmetry}\n\n{title.strip()} - Geometry Optimization\n\n{charge} {multiplicity}\n"+"\n".join(rows)+"\n"
        job2=f"--Link1--\n{resources}#p {functional}/{basis_set} Geom=Check Guess=Read {config['keyword']}{symmetry}{route_extra}\n\n{title.strip()} - {config['name']}\n\n{charge} {multiplicity}\n"
        if config["frequency_required"]: job2+=f"\n{frequency:.8f}\n"
        content=job1+"\n"+job2
    return {"filename":safe+".gjf","content":content,"checkpoint":checkpoint,
            "calculation_name":config["name"],"route":route if not config["optimize_first"] else job2.splitlines()[3],
            "warnings":["This file prepares a Gaussian job; it does not execute Gaussian.","Verify route keywords, charge, multiplicity, basis-set suitability and checkpoint workflow for your scientific system."]}
