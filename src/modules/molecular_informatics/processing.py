"""RDKit molecular structure, descriptor, conformer and geometry services.

3D coordinates are generated with ETKDG and are initial conformer coordinates.
No force-field minimization or quantum-chemical optimization is implied.
"""
from __future__ import annotations
import base64
import itertools
import math
from pathlib import Path
from typing import Any

from rdkit import Chem, rdBase
from rdkit.Chem import AllChem, Descriptors, Draw, rdMolDescriptors
from rdkit.Chem.Draw import rdMolDraw2D
from rdkit.Chem.rdchem import Mol
from rdkit.Geometry import Point3D
from rdkit.Chem import rdMolTransforms

MAX_UPLOAD_BYTES = 20 * 1024 * 1024
ALLOWED_MOLECULAR_EXTENSIONS = {".sdf", ".mol", ".mol2"}

def _mol_from_smiles(smiles: str) -> Mol:
    if not isinstance(smiles, str) or not smiles.strip():
        raise ValueError("Enter a SMILES string.")
    if len(smiles) > 10000:
        raise ValueError("SMILES input is too long (maximum 10,000 characters).")
    mol = Chem.MolFromSmiles(smiles.strip())
    if mol is None:
        raise ValueError("RDKit could not parse this SMILES. Check atom symbols, brackets, charges, ring closures and bond notation.")
    return mol

def _descriptors(mol: Mol) -> dict[str, Any]:
    values = {
        "molecular_weight_g_mol": Descriptors.MolWt(mol),
        "exact_molecular_weight_g_mol": Descriptors.ExactMolWt(mol),
        "logp": Descriptors.MolLogP(mol),
        "tpsa_angstrom2": rdMolDescriptors.CalcTPSA(mol),
        "h_bond_donors": rdMolDescriptors.CalcNumHBD(mol),
        "h_bond_acceptors": rdMolDescriptors.CalcNumHBA(mol),
        "rotatable_bonds": rdMolDescriptors.CalcNumRotatableBonds(mol),
        "heavy_atom_count": mol.GetNumHeavyAtoms(),
        "atom_count_without_hydrogens": mol.GetNumAtoms(),
        "ring_count": rdMolDescriptors.CalcNumRings(mol),
        "aromatic_ring_count": rdMolDescriptors.CalcNumAromaticRings(mol),
        "aliphatic_ring_count": rdMolDescriptors.CalcNumAliphaticRings(mol),
        "fraction_csp3": rdMolDescriptors.CalcFractionCSP3(mol),
        "molar_refractivity": Descriptors.MolMR(mol),
        "qed": Descriptors.qed(mol),
        "bertz_complexity": Descriptors.BertzCT(mol),
        "balaban_j": Descriptors.BalabanJ(mol),
        "chi0v": Descriptors.Chi0v(mol),
        "chi1v": Descriptors.Chi1v(mol),
        "kappa1": Descriptors.Kappa1(mol),
        "kappa2": Descriptors.Kappa2(mol),
        "kappa3": Descriptors.Kappa3(mol),
    }
    return {k: (float(v) if isinstance(v, (int,float)) else v) for k,v in values.items()}

def _all_rdkit_descriptors(mol: Mol) -> dict[str, float | None]:
    result = {}
    for name, fn in Descriptors._descList:
        try:
            value = float(fn(mol))
            result[name] = value if math.isfinite(value) else None
        except Exception:
            result[name] = None
    return result

def _svg_2d(mol: Mol) -> str:
    copy = Chem.Mol(mol)
    rdMolDescriptors.CalcMolFormula(copy)
    from rdkit.Chem import rdDepictor
    rdDepictor.Compute2DCoords(copy)
    drawer = rdMolDraw2D.MolDraw2DSVG(640, 440)
    opts = drawer.drawOptions()
    opts.addAtomIndices = False
    opts.bondLineWidth = 2.0
    drawer.DrawMolecule(copy)
    drawer.FinishDrawing()
    return drawer.GetDrawingText()

def _geometry(mol: Mol, conf_id: int = 0) -> dict[str, Any]:
    conf = mol.GetConformer(conf_id)
    bonds = []
    for bond in mol.GetBonds():
        i, j = bond.GetBeginAtomIdx(), bond.GetEndAtomIdx()
        length = rdMolTransforms.GetBondLength(conf, i, j)
        bonds.append({"atom_1": i, "element_1": mol.GetAtomWithIdx(i).GetSymbol(),
                      "atom_2": j, "element_2": mol.GetAtomWithIdx(j).GetSymbol(),
                      "bond_type": str(bond.GetBondType()), "length_angstrom": float(length)})
    angles = []
    for center in mol.GetAtoms():
        neighbors = [n.GetIdx() for n in center.GetNeighbors()]
        for i, k in itertools.combinations(neighbors, 2):
            value = rdMolTransforms.GetAngleDeg(conf, i, center.GetIdx(), k)
            angles.append({"atom_1": i, "center_atom": center.GetIdx(), "atom_3": k,
                           "angle_degrees": float(value)})
            if len(angles) >= 250: break
        if len(angles) >= 250: break
    dihedrals = []
    seen = set()
    for bond in mol.GetBonds():
        j, k = bond.GetBeginAtomIdx(), bond.GetEndAtomIdx()
        left = [a.GetIdx() for a in mol.GetAtomWithIdx(j).GetNeighbors() if a.GetIdx() != k]
        right = [a.GetIdx() for a in mol.GetAtomWithIdx(k).GetNeighbors() if a.GetIdx() != j]
        for i in left:
            for l in right:
                key = min((i,j,k,l),(l,k,j,i))
                if key in seen: continue
                seen.add(key)
                value = rdMolTransforms.GetDihedralDeg(conf, i,j,k,l)
                dihedrals.append({"atoms":[i,j,k,l],"dihedral_degrees":float(value)})
                if len(dihedrals) >= 250: break
            if len(dihedrals) >= 250: break
        if len(dihedrals) >= 250: break
    return {"bond_lengths":bonds,"bond_angles":angles,"dihedral_angles":dihedrals,
            "units":"Å for bond lengths; degrees for angles and dihedrals",
            "note":"Values are measured from the displayed generated or uploaded coordinates; they are not evidence of an optimized equilibrium geometry."}

def _structure_payload(mol: Mol, source: str, include_all_descriptors: bool = True) -> dict[str, Any]:
    Chem.SanitizeMol(mol)
    canonical = Chem.MolToSmiles(mol, canonical=True, isomericSmiles=False)
    isomeric = Chem.MolToSmiles(mol, canonical=True, isomericSmiles=True)
    formula = rdMolDescriptors.CalcMolFormula(mol)
    heavy = Chem.RemoveHs(Chem.Mol(mol))
    svg = _svg_2d(heavy)
    # Retain genuine uploaded 3D coordinates when present; otherwise create
    # a new ETKDGv3 conformer. Add explicit hydrogens with coordinates.
    has_uploaded_3d = mol.GetNumConformers() > 0 and mol.GetConformer().Is3D()
    if has_uploaded_3d:
        mol3d = Chem.AddHs(Chem.Mol(mol), addCoords=True)
        geometry_status = "Uploaded 3D coordinates retained; hydrogens were added with coordinates. No MMFF/UFF or quantum-chemical geometry optimization was performed."
    else:
        mol3d = Chem.AddHs(Chem.Mol(mol))
        params = AllChem.ETKDGv3()
        params.randomSeed = 0xC0FFEE
        params.useRandomCoords = False
        status = AllChem.EmbedMolecule(mol3d, params)
        if status != 0:
            params.useRandomCoords = True
            status = AllChem.EmbedMolecule(mol3d, params)
        if status != 0:
            raise ValueError("RDKit could not generate a 3D conformer for this structure. Try another SMILES or a different input format.")
        geometry_status = "Initial ETKDG conformer; no MMFF/UFF or quantum-chemical geometry optimization was performed."
    conf = mol3d.GetConformer()
    atoms = []
    for atom in mol3d.GetAtoms():
        pos = conf.GetAtomPosition(atom.GetIdx())
        atoms.append({"index":atom.GetIdx(),"element":atom.GetSymbol(),
                      "x":float(pos.x),"y":float(pos.y),"z":float(pos.z),
                      "formal_charge":atom.GetFormalCharge(),"is_aromatic":atom.GetIsAromatic()})
    bonds = [{"begin":b.GetBeginAtomIdx(),"end":b.GetEndAtomIdx(),
              "order":float(b.GetBondTypeAsDouble()),"aromatic":b.GetIsAromatic()}
             for b in mol3d.GetBonds()]
    mol_block = Chem.MolToMolBlock(mol3d)
    sdf = mol_block.rstrip() + "\n$$$$\n"
    desc = _descriptors(mol)
    return {
        "source":source,"rdkit_version":rdBase.rdkitVersion,
        "formula":formula,"canonical_smiles":canonical,"isomeric_smiles":isomeric,
        "descriptors":desc,
        "all_rdkit_descriptors":_all_rdkit_descriptors(mol) if include_all_descriptors else {},
        "atom_count":mol.GetNumAtoms(),"heavy_atom_count":mol.GetNumHeavyAtoms(),
        "svg_2d":svg,"atoms_3d":atoms,"bonds_3d":bonds,
        "mol_block":mol_block,"sdf_text":sdf,
        "geometry":_geometry(mol3d),
        "geometry_status":geometry_status,
        "warnings":["Generated 3D coordinates are initial computational geometry only. They are not necessarily energy-minimized, experimentally validated or quantum-chemically optimized.",
                    "Descriptor values are calculated from the parsed molecular graph; verify protonation, tautomeric state, stereochemistry and salt handling for your intended chemistry."]
    }

def analyze_smiles(smiles: str, include_all_descriptors: bool = True) -> dict[str, Any]:
    mol = _mol_from_smiles(smiles)
    return _structure_payload(mol, "SMILES input", include_all_descriptors)

def parse_structure_file(filename: str, content: bytes, include_all_descriptors: bool = True) -> dict[str, Any]:
    ext = Path(filename).suffix.lower()
    if ext not in {".sdf",".mol",".mol2"}:
        raise ValueError("Supported structure formats are SDF, MOL and MOL2.")
    if not content:
        raise ValueError("The uploaded structure file is empty.")
    if len(content) > MAX_UPLOAD_BYTES:
        raise ValueError("The structure file exceeds the 20 MB upload limit.")
    try:
        text = content.decode("utf-8", errors="replace")
        mols = []
        if ext == ".sdf":
            supplier = Chem.ForwardSDMolSupplier(__import__("io").BytesIO(content), sanitize=True, removeHs=False)
            mols = [m for m in supplier if m is not None]
        elif ext == ".mol":
            mol = Chem.MolFromMolBlock(text, sanitize=True, removeHs=False, strictParsing=True)
            mols = [mol] if mol is not None else []
        elif ext == ".mol2":
            mol = Chem.MolFromMol2Block(text, sanitize=True, removeHs=False)
            mols = [mol] if mol is not None else []
    except Exception as exc:
        raise ValueError(f"RDKit could not read this {ext[1:].upper()} file: {exc}") from exc
    if not mols:
        raise ValueError(f"No valid molecule could be parsed from this {ext[1:].upper()} file.")
    result = _structure_payload(mols[0], f"{ext[1:].upper()} upload", include_all_descriptors)
    result["molecules_in_file"] = len(mols)
    if len(mols) > 1:
        result["warnings"].append("This file contains multiple records. The first valid molecule is displayed; upload individual records to inspect the others.")
    return result

def export_structure(smiles: str, file_format: str = "sdf") -> dict[str, str]:
    mol = Chem.AddHs(_mol_from_smiles(smiles))
    params = AllChem.ETKDGv3()
    params.randomSeed = 0xC0FFEE
    if AllChem.EmbedMolecule(mol, params) != 0:
        raise ValueError("Could not generate 3D coordinates for export.")
    fmt = file_format.lower()
    if fmt == "sdf":
        content = Chem.MolToMolBlock(mol).rstrip() + "\n$$$$\n"
        filename, mime = "chemverse-molecule.sdf", "chemical/x-mdl-sdfile"
    elif fmt == "mol":
        content = Chem.MolToMolBlock(mol)
        filename, mime = "chemverse-molecule.mol", "chemical/x-mdl-molfile"
    else:
        raise ValueError("Available structure downloads are SDF and MOL.")
    return {"filename":filename,"mime_type":mime,
            "content_base64":base64.b64encode(content.encode("utf-8")).decode("ascii")}
