from fastapi.testclient import TestClient
import pytest

from src.backend.api.main import app
from src.modules.spectroscopy import processing


def test_spectroscopy_upload_analyze_and_calibration(tmp_path, monkeypatch):
    monkeypatch.setattr(processing, "DATA_DIR", tmp_path)
    client = TestClient(app)
    content = b"wavelength,absorbance\n400,0.1\n450,0.3\n500,0.8\n550,0.4\n600,0.2\n"
    uploaded = client.post("/api/v1/spectroscopy/upload", files={"file":("uvvis.csv",content,"text/csv")})
    assert uploaded.status_code == 200
    file_id = uploaded.json()["file_id"]
    analyzed = client.post("/api/v1/spectroscopy/analyze", json={
        "file_id":file_id,"technique":"uv_vis","x_column":"wavelength",
        "y_column":"absorbance","signal_mode":"absorbance"
    })
    assert analyzed.status_code == 200
    assert analyzed.json()["lambda_max"]["wavelength"] == 500
    calibration = client.post("/api/v1/spectroscopy/beer-lambert", json={
        "concentrations":[0,1,2],"absorbances":[0.1,0.3,0.5],"unknown_absorbance":0.4
    })
    assert calibration.status_code == 200
    assert calibration.json()["unknown_concentration"] == pytest.approx(1.5)


def test_spectroscopy_rejects_invalid_file_extension():
    client = TestClient(app)
    response = client.post("/api/v1/spectroscopy/upload", files={"file":("bad.pdf",b"data","application/pdf")})
    assert response.status_code == 422


def test_spectroscopy_delete_uploaded_file(tmp_path, monkeypatch):
    monkeypatch.setattr(processing, "DATA_DIR", tmp_path)
    client = TestClient(app)
    content = b"wavelength,absorbance\n400,0.1\n450,0.3\n500,0.8\n"
    uploaded = client.post("/api/v1/spectroscopy/upload", files={"file":("delete-me.csv",content,"text/csv")})
    assert uploaded.status_code == 200
    file_id = uploaded.json()["file_id"]
    stored = tmp_path / uploaded.json()["stored_filename"]
    assert stored.exists()
    deleted = client.delete(f"/api/v1/spectroscopy/files/{file_id}")
    assert deleted.status_code == 200
    assert deleted.json()["deleted"] is True
    assert not stored.exists()
    assert client.delete(f"/api/v1/spectroscopy/files/{file_id}").status_code == 404
