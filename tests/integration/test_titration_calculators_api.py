from fastapi.testclient import TestClient

from src.backend.api.main import app

client = TestClient(app)


def test_all_seven_titration_endpoints_are_registered():
    endpoints = {
        "/api/v1/calculators/titration/acid-base",
        "/api/v1/calculators/titration/molarity",
        "/api/v1/calculators/titration/normality",
        "/api/v1/calculators/titration/equivalent-weight",
        "/api/v1/calculators/titration/endpoint-analysis",
        "/api/v1/calculators/titration/curve",
        "/api/v1/calculators/titration/unknown-concentration",
    }
    # FastAPI may represent included routers internally rather than exposing
    # every endpoint as a direct app.routes entry. OpenAPI is the public route map.
    paths = set(app.openapi()["paths"])
    assert endpoints.issubset(paths)


def test_invalid_titration_curve_returns_422():
    response = client.post("/api/v1/calculators/titration/curve", json={
        "curve_type": "weak_acid_strong_base",
        "analyte_concentration": 0.1, "analyte_concentration_unit": "M",
        "analyte_volume": 25, "analyte_volume_unit": "mL",
        "titrant_concentration": 0.1, "titrant_concentration_unit": "M",
        "ka": 0, "points": 81})
    assert response.status_code == 422
