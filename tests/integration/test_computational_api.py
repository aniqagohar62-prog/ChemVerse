from fastapi.testclient import TestClient
from src.backend.api.main import app


def test_computational_settings_and_generation_api():
    client=TestClient(app)
    settings=client.get("/api/v1/computational/settings")
    assert settings.status_code==200
    assert "tddft" in settings.json()["objectives"]
    response=client.post("/api/v1/computational/generate",json={
      "smiles":"CCO","filename":"ethanol_test","functional":"B3LYP","basis_set":"6-31G(d)",
      "objective":"optimization","memory":"4GB","processors":2,"charge":0,"multiplicity":1})
    assert response.status_code==200
    assert response.json()["filename"]=="ethanol_test.gjf"
    assert response.json()["content_base64"]


def test_computational_log_parser_api():
    client=TestClient(app)
    log=b" Entering Gaussian System\n Gaussian 16: Revision C.01\n SCF Done: E(RB3LYP) = -40.123456 A.U. after 10 cycles\n Normal termination of Gaussian 16\n"
    response=client.post("/api/v1/computational/logs/parse",files={"file":("test.log",log,"text/plain")})
    assert response.status_code==200
    assert response.json()["termination"]["normal"]
