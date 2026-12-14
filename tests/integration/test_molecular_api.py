from fastapi.testclient import TestClient
from src.backend.api.main import app


def test_molecular_analyze_endpoint():
    client = TestClient(app)
    response = client.post("/api/v1/molecular/analyze", json={"smiles":"CCO"})
    assert response.status_code == 200
    data = response.json()
    assert data["formula"] == "C2H6O"
    assert data["atoms_3d"] and data["geometry"]["bond_lengths"]


def test_molecular_analyze_rejects_invalid_smiles():
    client = TestClient(app)
    response = client.post("/api/v1/molecular/analyze", json={"smiles":"invalid%%%smiles"})
    assert response.status_code == 422


def test_molecular_export_endpoint():
    client = TestClient(app)
    response = client.post("/api/v1/molecular/export", json={"smiles":"CCO","file_format":"sdf"})
    assert response.status_code == 200
    assert response.json()["filename"].endswith(".sdf")
