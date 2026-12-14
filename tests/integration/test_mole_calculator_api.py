"""Integration tests for the mole calculator API endpoint."""
import asyncio

import httpx
import pytest

from src.backend.api.main import app


def api_request(payload):
    async def send():
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://chemverse.test") as client:
            return await client.post("/api/v1/calculators/moles", json=payload)
    return asyncio.run(send())


@pytest.mark.parametrize(
    ("payload", "expected", "unit"),
    [
        ({"mode": "mass_to_moles", "quantity": 18.015, "unit": "g", "formula": "H2O"}, 1.0, "mol"),
        ({"mode": "moles_to_mass", "quantity": 1, "unit": "mol", "formula": "H2O"}, 18.015, "g"),
        ({"mode": "particles_to_moles", "quantity": 6.02214076e23, "unit": "particles"}, 1.0, "mol"),
        ({"mode": "moles_to_particles", "quantity": 1, "unit": "mol"}, 6.02214076e23, "particles"),
    ],
)
def test_mole_calculator_endpoint(payload, expected, unit):
    response = api_request(payload)
    assert response.status_code == 200
    body = response.json()
    assert body["result_quantity"] == pytest.approx(expected, rel=1e-6)
    assert body["result_unit"] == unit
    assert body["calculation_steps"]
    assert body["constant_source"]


@pytest.mark.parametrize(
    "payload",
    [
        {"mode": "mass_to_moles", "quantity": 1, "unit": "mol", "formula": "H2O"},
        {"mode": "moles_to_mass", "quantity": 1, "unit": "g", "formula": "H2O"},
        {"mode": "mass_to_moles", "quantity": 1, "unit": "g"},
        {"mode": "particles_to_moles", "quantity": -1, "unit": "particles"},
        {"mode": "particles_to_moles", "quantity": 1.5, "unit": "particles"},
        {"mode": "not-a-mode", "quantity": 1, "unit": "mol"},
        {"mode": "moles_to_particles", "quantity": 1, "unit": "mol", "unexpected": True},
    ],
)
def test_mole_calculator_rejects_invalid_requests(payload):
    response = api_request(payload)
    assert response.status_code == 422
    assert "detail" in response.json()
