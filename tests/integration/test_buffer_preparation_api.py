from fastapi.testclient import TestClient

from src.backend.api.main import app

client = TestClient(app)


def test_acidic_buffer_api():
    response = client.post("/api/v1/calculators/buffer-preparation", json={
        "buffer_type": "acidic", "target_ph": 4.76, "pka": 4.76,
        "total_concentration": 0.1, "concentration_unit": "M",
        "final_volume": 1, "volume_unit": "L",
    })
    assert response.status_code == 200
    data = response.json()
    assert data["conjugate_pair_ratio"] == 1
    assert data["acid_form_amount_mol"] == 0.05
    assert data["base_form_amount_mol"] == 0.05
    assert data["preparation_instructions"]


def test_basic_buffer_api_and_optional_molar_masses():
    response = client.post("/api/v1/calculators/buffer-preparation", json={
        "buffer_type": "basic", "target_ph": 9.25, "pka": 9.25,
        "total_concentration": 0.2, "final_volume": 500, "volume_unit": "mL",
        "acid_form_molar_mass": 53.49, "base_form_molar_mass": 17.03,
    })
    assert response.status_code == 200
    data = response.json()
    assert data["acid_form_mass_g"] is not None
    assert data["base_form_mass_g"] is not None


def test_buffer_api_rejects_only_one_molar_mass():
    response = client.post("/api/v1/calculators/buffer-preparation", json={
        "buffer_type": "acidic", "target_ph": 5, "pka": 5,
        "total_concentration": 0.1, "acid_form_molar_mass": 60,
    })
    assert response.status_code == 422


def test_buffer_api_rejects_extra_fields():
    response = client.post("/api/v1/calculators/buffer-preparation", json={
        "buffer_type": "acidic", "target_ph": 5, "pka": 5,
        "total_concentration": 0.1, "unexpected": "value",
    })
    assert response.status_code == 422
