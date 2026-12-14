import io, zipfile, base64
import pytest
from src.modules.nlo_gjf_generator.service import generate_one, parse_gaussian_log, generate_batch
from src.modules.nlo_gjf_generator.settings import configure_calculation


def test_single_smiles_to_gaussian_input():
    result=generate_one("CCO","ethanol","CAM-B3LYP","6-31+G(d,p)","optimization")
    assert result["filename"]=="ethanol.gjf"
    assert result["formula"]=="C2H6O"
    assert "#p CAM-B3LYP/6-31+G(d,p) Opt" in result["content"]
    assert "%chk=ethanol.chk" in result["content"]
    assert result["optimization_converged"]


def test_tddft_template_and_frequency_template():
    td=generate_one("CCO","td","B3LYP","6-31G(d)","tddft")
    assert "TD(NStates=10)" in td["content"]
    freq=generate_one("CCO","freq","B3LYP","6-31G(d)","frequency")
    assert "--Link1--" in freq["content"] and "Freq" in freq["content"]


def test_dynamic_frequency_rejects_nan_and_zero():
    with pytest.raises(ValueError): configure_calculation("beta_dynamic",float("nan"))
    with pytest.raises(ValueError): configure_calculation("beta_dynamic",0)


def test_gaussian_log_parses_energy_dipole_and_source_lines():
    text=""" Entering Gaussian System
 Gaussian 16: Revision C.01
 Charge = 0 Multiplicity = 1
 SCF Done: E(RB3LYP) = -40.123456 A.U. after 10 cycles
 Dipole moment (field-independent basis, Debye):
 X= 0.1000 Y= 0.2000 Z= 0.3000 Tot= 0.3742
 Excited State   1: Singlet-A  4.1234 eV  300.50 nm  f=0.1234
 Normal termination of Gaussian 16
"""
    r=parse_gaussian_log("test.log",text.encode())
    assert r["termination"]["normal"]
    assert r["properties"]["total_electronic_energy"]["value"]==-40.123456
    assert r["properties"]["dipole_moment"]["magnitude_debye"]==0.3742
    state=r["properties"]["excited_states"]["values"][0]
    assert state["wavelength_nm"]==300.50 and state["source"]["line"]==7
    assert r["properties"]["homo_ev"] is None
    assert r["properties"]["nlo"]["beta_total"] is None


def test_incomplete_gaussian_log_flagged():
    text=" Entering Gaussian System\n Gaussian 16: Revision C.01\n Error termination via Lnk1e\n"
    r=parse_gaussian_log("failed.out",text.encode())
    assert not r["termination"]["normal"]
    assert r["termination"]["error_lines"]


def test_invalid_log_rejected():
    with pytest.raises(ValueError): parse_gaussian_log("bad.log",b"not gaussian")


def test_batch_csv_generates_zip_and_row_failures():
    csv=b"Name,SMILES\nethanol,CCO\nbad,not-a-smiles-%%%\nbenzene,c1ccccc1\n"
    settings={"functional":"B3LYP","basis_set":"6-31G(d)","objective":"optimization","memory":"4GB","processors":2,"charge":0,"multiplicity":1,"frequency":None,"title":"Batch"}
    r=generate_batch("molecules.csv",csv,settings)
    assert r["success_count"]==2 and r["failure_count"]==1
    z=zipfile.ZipFile(io.BytesIO(base64.b64decode(r["zip_base64"])))
    assert len([n for n in z.namelist() if n.endswith(".gjf")])==2
    assert "batch_errors.csv" in z.namelist()
