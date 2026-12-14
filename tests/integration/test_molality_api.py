"""Integration tests for the molality API endpoint."""
import asyncio

import httpx
import pytest

from src.backend.api.main import app


def api_request(payload):
    async def send():
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://chemverse.test") as client:
            return await client.post("/api/v1/calculators/molality", json=payload)
    return asyncio.run(send())


@pytest.mark.parametrize("payload, expected", [
    ({"basis": "amount", "quantity": 0.1, "unit": "mol", "solvent_mass": 0.5, "solvent_mass_unit": "kg"}, 0.2),
    ({"basis": "amount", "quantity": 100, "unit": "mmol", "solvent_mass": 250, "solvent_mass_unit": "g"}, 0.4),
    ({"basis": "mass", "quantity": 5.844, "unit": "g", "solvent_mass": 0.5, "solvent_mass_unit": "kg", "formula": "NaCl"}, 0.2),
])
def test_molality_endpoint_returns_expected_concentration(payload, expected):
    response = api_request(payload)
    assert response.status_code == 200
    body = response.json()
    assert body["molality_mol_kg"] == pytest.approx(expected, rel=2e-4)
    assert body["molality_mmol_kg"] == pytest.approx(expected * 1000, rel=2e-4)
    assert body["calculation_steps"]
    assert body["source"]


@pytest.mark.parametrize("payload", [
    {"basis": "amount", "quantity": 1, "unit": "g", "solvent_mass": 1, "solvent_mass_unit": "kg"},
    {"basis": "mass", "quantity": 1, "unit": "g", "solvent_mass": 1, "solvent_mass_unit": "kg"},
    {"basis": "amount", "quantity": 1, "unit": "mol", "solvent_mass": 0, "solvent_mass_unit": "kg"},
    {"basis": "amount", "quantity": 1, "unit": "mol", "solvent_mass": 1, "solvent_mass_unit": "kg", "unexpected": True},
    {"basis": "unsupported", "quantity": 1, "unit": "mol", "solvent_mass": 1, "solvent_mass_unit": "kg"},
])
def test_molality_endpoint_rejects_invalid_inputs(payload):
    response = api_request(payload)
    assert response.status_code == 422
    assert "detail" in response.json()
