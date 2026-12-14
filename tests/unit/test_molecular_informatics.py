import pytest
from rdkit import Chem
from src.modules.molecular_informatics import processing


def test_smiles_structure_and_identifiers():
    result = processing.analyze_smiles("C[C@@H](C(=O)O)N")
    assert result["formula"] == "C3H7NO2"
    assert result["canonical_smiles"]
    assert "@@" in result["isomeric_smiles"] or "@@" in result["canonical_smiles"] or "@" in result["isomeric_smiles"]
    assert "<svg" in result["svg_2d"]
    assert result["atoms_3d"] and result["bonds_3d"]


def test_core_rdkit_descriptors_present():
    result = processing.analyze_smiles("CCO")
    d = result["descriptors"]
    assert d["molecular_weight_g_mol"] == pytest.approx(46.069, abs=0.01)
    assert d["h_bond_donors"] == 1
    assert d["h_bond_acceptors"] == 1
    assert d["heavy_atom_count"] == 3
    assert len(result["all_rdkit_descriptors"]) > 100


def test_geometry_is_calculated_from_generated_conformer():
    result = processing.analyze_smiles("CCO")
    g = result["geometry"]
    assert len(g["bond_lengths"]) >= 2
    assert len(g["bond_angles"]) >= 1
    assert g["units"].startswith("Å")
    assert "not evidence of an optimized" in g["note"]


def test_sdf_and_mol_upload():
    result = processing.analyze_smiles("CCO")
    mol = processing.parse_structure_file("ethanol.mol", result["mol_block"].encode())
    assert mol["formula"] == "C2H6O"
    sdf = processing.parse_structure_file("ethanol.sdf", result["sdf_text"].encode())
    assert sdf["formula"] == "C2H6O"


def test_invalid_smiles_and_unsupported_file_rejected():
    with pytest.raises(ValueError, match="could not parse"):
        processing.analyze_smiles("not-a-valid-smiles-%%%")
    with pytest.raises(ValueError, match="Supported structure formats"):
        processing.parse_structure_file("molecule.xyz", b"data")


def test_sdf_export_contains_record_terminator():
    result = processing.export_structure("CCO", "sdf")
    import base64
    content = base64.b64decode(result["content_base64"]).decode()
    assert "$$$$" in content


def test_uploaded_3d_coordinates_are_retained():
    from rdkit.Chem import AllChem
    mol = Chem.AddHs(Chem.MolFromSmiles("CC"))
    assert AllChem.EmbedMolecule(mol, randomSeed=7) == 0
    block = Chem.MolToMolBlock(mol)
    result = processing.parse_structure_file("ethane.mol", block.encode())
    assert result["geometry_status"].startswith("Uploaded 3D coordinates retained")
    assert len(result["geometry"]["bond_lengths"]) >= 1
