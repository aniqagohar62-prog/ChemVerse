"""Computational Chemistry Studio services.

Gaussian outputs are parsed from actual source sections. Missing properties remain
None; the parser never fabricates values or labels calculated transitions as data.
"""
from __future__ import annotations
import io, math, re, zipfile, tempfile
from pathlib import Path
from typing import Any
import cclib
import numpy as np
import pandas as pd
from rdkit import Chem
from rdkit.Chem import rdMolDescriptors
from .molecular_generator import generate_molecule_from_smiles
from .gaussian_generator import generate_gaussian_input

MAX_FILE=25*1024*1024
MAX_BATCH_ROWS=250
FUNCTIONALS=["B3LYP","PBE0","M06-2X","CAM-B3LYP","wB97XD"]
BASIS_SETS=["6-31G(d)","6-31+G(d,p)","6-311G(d,p)","6-311++G(d,p)","def2-SVP","def2-TZVP"]
OBJECTIVES={
 "optimization":"Geometry optimization","single_point":"Single-point energy",
 "frequency":"Frequency calculation","tddft":"TDDFT excited states",
 "alpha":"Static polarizability (alpha)","beta":"Static first hyperpolarizability (beta)",
 "beta_dynamic":"Dynamic first hyperpolarizability (beta)",
 "gamma":"Static second hyperpolarizability (gamma)","gamma_dynamic":"Dynamic second hyperpolarizability (gamma)"
}
def _validate_smiles(smiles):
 if not isinstance(smiles,str) or not smiles.strip() or len(smiles)>10000: raise ValueError("Enter a SMILES string (maximum 10,000 characters).")
 mol=Chem.MolFromSmiles(smiles.strip())
 if mol is None: raise ValueError("RDKit could not parse the supplied SMILES.")
 return mol

def generate_one(smiles, filename, functional, basis_set, objective, memory="8GB",
 processors=8, charge=0, multiplicity=1, frequency=None, title="Computational Chemistry Calculation", extra_keywords=""):
 mol=_validate_smiles(smiles)
 generated=generate_molecule_from_smiles(smiles)
 built=generate_gaussian_input(generated["coordinates"],filename,functional,basis_set,objective,
   memory,processors,charge,multiplicity,frequency,title,extra_keywords)
 return {"filename":built["filename"],"content":built["content"],"formula":rdMolDescriptors.CalcMolFormula(Chem.RemoveHs(mol)),
   "canonical_smiles":Chem.MolToSmiles(mol,canonical=True),"atom_count":generated["total_atoms"],
   "heavy_atom_count":generated["heavy_atoms"],"optimization_method":generated["optimization_method"],
   "optimization_status":generated["optimization_status"],"warnings":built["warnings"],
   "optimization_converged":generated["optimization_status"]==0}

def generate_batch(file_name,content,settings):
 ext=Path(file_name).suffix.lower()
 if ext not in {".csv",".xlsx",".xls"}: raise ValueError("Batch upload must be CSV, XLSX or XLS.")
 if len(content)>MAX_FILE: raise ValueError("Batch file exceeds the 25 MB upload limit.")
 try:
  df=pd.read_csv(io.BytesIO(content)) if ext==".csv" else pd.read_excel(io.BytesIO(content))
 except Exception as exc: raise ValueError(f"Could not read spreadsheet: {exc}") from exc
 if df.empty: raise ValueError("Spreadsheet is empty.")
 if len(df)>MAX_BATCH_ROWS: raise ValueError(f"Batch processing is limited to {MAX_BATCH_ROWS} rows.")
 cols=[str(c) for c in df.columns]
 smiles_col=next((c for c in cols if c.strip().lower() in {"smiles","smi","canonical_smiles"}),None)
 if not smiles_col: raise ValueError("A SMILES column is required. Name it SMILES, SMI or canonical_smiles.")
 name_col=next((c for c in cols if c.strip().lower() in {"name","molecule","molecule_name","id"}),None)
 files=[]; failures=[]
 for idx,row in df.iterrows():
  raw=row[smiles_col]
  if pd.isna(raw) or not str(raw).strip():
   failures.append({"row":int(idx)+2,"smiles":"","error":"Empty SMILES"}); continue
  label=str(row[name_col]) if name_col and pd.notna(row[name_col]) else f"molecule_{idx+1}"
  safe=re.sub(r"[^A-Za-z0-9_-]","_",label).strip("_") or f"molecule_{idx+1}"
  filename=f"{idx+1:04d}_{safe}"
  try:
   item=generate_one(str(raw).strip(),filename,title=f"{settings.get('title','Batch Gaussian Calculation')} - {label}",**{k:v for k,v in settings.items() if k!="title"})
   files.append(item)
  except Exception as exc: failures.append({"row":int(idx)+2,"smiles":str(raw),"error":str(exc)})
 if not files: raise ValueError("No Gaussian inputs were generated. Review row-level errors.")
 buf=io.BytesIO()
 with zipfile.ZipFile(buf,"w",zipfile.ZIP_DEFLATED) as z:
  for item in files: z.writestr(item["filename"],item["content"])
  if failures: z.writestr("batch_errors.csv",pd.DataFrame(failures).to_csv(index=False))
 return {"files":[{k:v for k,v in x.items() if k!="content"} for x in files],
  "failures":failures,"success_count":len(files),"failure_count":len(failures),
  "zip_base64":__import__("base64").b64encode(buf.getvalue()).decode("ascii"),
  "zip_filename":"ChemVerse_Gaussian_Batch.zip"}

def _line_ref(lines,idx,section):
 return {"section":section,"line":idx+1,"excerpt":lines[idx].strip()[:240]}
def _find(lines,patterns):
 for i,line in enumerate(lines):
  for pattern in patterns:
   m=re.search(pattern,line,re.I)
   if m: return m,i
 return None,None

def parse_gaussian_log(filename,content):
 if Path(filename).suffix.lower() not in {".log",".out"}: raise ValueError("Upload a Gaussian .log or .out file.")
 if not content or len(content)>MAX_FILE: raise ValueError("Log file is empty or exceeds the 25 MB limit.")
 text=content.decode("utf-8",errors="replace")
 lines=text.splitlines()
 if not any(("Entering Gaussian" in x or "Gaussian" in x and "Revision" in x) for x in lines[:100]):
  raise ValueError("The file does not appear to contain a Gaussian output header.")
 termination_events=[]
 for i,line in enumerate(lines):
  if "Normal termination of Gaussian" in line: termination_events.append((i,"normal"))
  if "Error termination" in line or "l9999.exe" in line.lower(): termination_events.append((i,"error"))
 normal=bool(termination_events and termination_events[-1][1]=="normal")
 error_lines=[{"line":i+1,"text":x.strip()[:240]} for i,x in enumerate(lines) if "Error termination" in x or "Convergence failure" in x or "l9999.exe" in x.lower()]
 def last_match(patterns,section):
  found=[]
  for i,line in enumerate(lines):
   for pattern in patterns:
    m=re.search(pattern,line,re.I)
    if m: found.append((m,i))
  if not found:return None,None
  return found[-1]
 properties={}
 def scalar(key,patterns,unit,section):
  m,i=last_match(patterns,section)
  if m:
   try: value=float(m.group(1).replace("D","E").replace("d","e"))
   except: value=None
   properties[key]={"value":value,"unit":unit,"source":_line_ref(lines,i,section)} if value is not None else None
  else: properties[key]=None
 scalar("total_electronic_energy",[r"SCF Done:\s+E\([^)]*\)\s*=\s*([-+\d.DEde]+)",r"EUMP2\s*=\s*([-+\d.DEde]+)"],"Hartree","SCF/energy")
 # Dipole: take last complete Gaussian dipole block.
 dipoles=[]
 for i,line in enumerate(lines):
  if "Dipole moment" in line and "Debye" in line:
   block={}
   for j in range(i+1,min(i+5,len(lines))):
    for axis in ("X","Y","Z","Tot"):
     mm=re.search(rf"{axis}=\s*([-+\d.]+)",lines[j])
     if mm:block[axis]=float(mm.group(1))
   if "Tot" in block: dipoles.append((block,i))
 if dipoles:
  b,i=dipoles[-1]; properties["dipole_moment"]={"components_debye":{k:b[k] for k in ("X","Y","Z") if k in b},"magnitude_debye":b["Tot"],"source":_line_ref(lines,i,"Dipole moment")}
 else: properties["dipole_moment"]=None
 # Charge/multiplicity from the last explicit charge/multiplicity line preceding a coordinate table.
 cm=[]
 for i,line in enumerate(lines):
  m=re.search(r"Charge\s*=\s*(-?\d+)\s+Multiplicity\s*=\s*(\d+)",line)
  if m:cm.append((int(m.group(1)),int(m.group(2)),i))
 if cm:
  q,mul,i=cm[-1];properties["charge"]={"value":q,"source":_line_ref(lines,i,"Charge and multiplicity")};properties["multiplicity"]={"value":mul,"source":_line_ref(lines,i,"Charge and multiplicity")}
 else: properties["charge"]=properties["multiplicity"]=None
 # cclib parser supplies orbital energies, excited states and optimized coordinates from recognized Gaussian sections.
 cc={}
 try:
  with tempfile.NamedTemporaryFile(mode="w",suffix=Path(filename).suffix or ".log",encoding="utf-8",delete=False) as handle:
   handle.write(text)
   temp_path=handle.name
  try:
   data=cclib.io.ccread(temp_path,quiet=True)
  finally:
   Path(temp_path).unlink(missing_ok=True)
  if data is not None:
   if hasattr(data,"scfenergies") and len(data.scfenergies):
    cc["scf_energy_ev"]=float(data.scfenergies[-1])
   if hasattr(data,"homos") and len(data.homos) and hasattr(data,"moenergies") and len(data.moenergies):
    homo=int(data.homos[-1]); orbital=np.asarray(data.moenergies[-1],dtype=float)
    if 0<=homo<len(orbital):
     cc["homo_ev"]=float(orbital[homo]); cc["homo_source"]="cclib parsed Gaussian orbital-energy section"
    if homo+1<len(orbital):
     cc["lumo_ev"]=float(orbital[homo+1]);cc["lumo_source"]="cclib parsed Gaussian orbital-energy section"
     if "homo_ev" in cc:cc["gap_ev"]=cc["lumo_ev"]-cc["homo_ev"]
   # Transition data are parsed below directly from Gaussian's Excited State lines
   # so every transition can carry its exact source line reference.
   if hasattr(data,"atomcoords") and len(data.atomcoords):
    cc["optimized_coordinates_angstrom"]=np.asarray(data.atomcoords[-1],dtype=float).tolist()
   if hasattr(data,"atomnos"):cc["atomic_numbers"]=np.asarray(data.atomnos,dtype=int).tolist()
   if hasattr(data,"charge"):cc["charge"]=int(data.charge)
   if hasattr(data,"mult"):cc["multiplicity"]=int(data.mult)
 except Exception as exc:
  cc["parser_note"]=f"cclib could not parse all standard sections: {str(exc)[:200]}"
 occ_ref=next((_line_ref(lines,i,"Alpha occupied orbital eigenvalues") for i,x in enumerate(lines) if "Alpha  occ. eigenvalues" in x or "Alpha occ. eigenvalues" in x),None)
 virt_ref=next((_line_ref(lines,i,"Alpha virtual orbital eigenvalues") for i,x in enumerate(lines) if "Alpha virt. eigenvalues" in x),None)
 for key in ("homo_ev","lumo_ev","gap_ev"):
  if key in cc:
   ref=occ_ref if key=="homo_ev" else virt_ref if key=="lumo_ev" else {"section":"Difference of parsed LUMO and HOMO energies","parser":"cclib"}
   properties[key]={"value":cc[key],"unit":"eV","source":ref or {"section":"cclib parsed Gaussian molecular orbital energy data","parser":"cclib"}}
  else: properties[key]=None
 for key in ("scf_energy_ev",):
  if key in cc:properties[key]={"value":cc[key],"unit":"eV","source":{"section":"Gaussian SCF energy","parser":"cclib"}}
 # Excited-state wavelengths are computed from parsed vertical transition energies only.
 transitions=[]
 for line_idx,line in enumerate(lines):
  match=re.search(r"Excited State\s+(\d+)\s*:\s*(.*?)\s+([-+\d.]+)\s+eV\s+([-+\d.]+)\s+nm\s+f\s*=\s*([-+\d.]+)",line,re.I)
  if match:
   transitions.append({"state":int(match.group(1)),"symmetry":match.group(2).strip(),
    "energy_ev":float(match.group(3)),"wavelength_nm":float(match.group(4)),
    "oscillator_strength":float(match.group(5)),
    "source":_line_ref(lines,line_idx,"Gaussian TDDFT Excited State")})
 if transitions:
  properties["excited_states"]={"values":transitions,"source":{"section":"Gaussian TDDFT Excited State lines","line_count":len(transitions)}}
  strongest=max((x for x in transitions if x["oscillator_strength"] is not None),key=lambda x:x["oscillator_strength"],default=None)
  properties["strongest_calculated_transition"]={"value":strongest,"note":"Calculated vertical transition; not an experimental lambda-max."} if strongest else None
 else:properties["excited_states"]=properties["strongest_calculated_transition"]=None
 if "optimized_coordinates_angstrom" in cc:
  properties["optimized_geometry"]={"coordinates_angstrom":cc["optimized_coordinates_angstrom"],"atomic_numbers":cc.get("atomic_numbers"),"source":{"section":"Standard orientation / optimized coordinates","parser":"cclib"}}
 else:properties["optimized_geometry"]=None
 # NLO properties: expose only explicit response-section evidence. Keep components and reported scalar summaries distinct.
 nlo={"alpha":None,"beta_total":None,"beta_vector_magnitude":None,"gamma_average":None}
 # Include verbatim response lines to aid manual verification; no guessed tensor values.
 response=[]
 for i,line in enumerate(lines):
  if re.search(r"polarizability|hyperpolarizability|beta\s*\(|gamma\s*\(|alpha\s*\(",line,re.I):
   response.append(_line_ref(lines,i,"NLO response output"))
 nlo["response_evidence"]=response[:200]
 nlo["interpretation_warning"]="Gaussian NLO output formats vary by route and version. No alpha/beta/gamma value is promoted unless a recognizable explicit scalar label is found; inspect response_evidence and source lines. Tensor components and static/dynamic character require manual/route-specific confirmation."
 properties["nlo"]=nlo
 # Formula only if atom numbers from cclib available and geometry parser returned.
 formula=None
 if cc.get("atomic_numbers"):
  try:
   rw=Chem.RWMol()
   for z in cc["atomic_numbers"]:rw.AddAtom(Chem.Atom(int(z)))
   # Coordinates alone lack bond orders; no formula from disconnected graph here. Use atomic-number count.
   from collections import Counter
   from rdkit.Chem import GetPeriodicTable
   counts=Counter(int(z) for z in cc["atomic_numbers"])
   formula=" ".join(GetPeriodicTable().GetElementSymbol(z)+(str(n) if n>1 else "") for z,n in sorted(counts.items()))
  except:pass
 properties["molecular_formula"]={"value":formula,"note":"Elemental composition inferred from parsed atom numbers; connectivity not reconstructed."} if formula else None
 return {"filename":Path(filename).name,"file_size_bytes":len(content),"gaussian_detected":True,
  "termination":{"normal":normal,"status":"normal" if normal else "incomplete_or_abnormal",
    "error_lines":error_lines[-30:],"note":"Normal termination is required before treating final properties as completed results."},
  "properties":properties,"parsed_sections":{"cclib_available":bool(cc),"cclib_fields":sorted(cc.keys()),
  "nlo_response_lines":len(response)},"warnings":[
   "A missing property is reported as null; this parser does not infer properties from absent calculations.",
   "TDDFT wavelengths are calculated vertical transitions, not experimental absorption maxima.",
   "NLO tensor conventions, units and frequency dependence must be verified against the specific Gaussian route and output section before publication.",
   "Coordinates and orbital data are reported only when parsed from recognized output sections."]}
