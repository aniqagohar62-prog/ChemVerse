"""Integration tests for the molarity API endpoint."""
import asyncio

import httpx
import pytest

from src.backend.api.main import app


def api_request(payload):
    async def send():
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://chemverse.test") as client:
            return await client.post("/api/v1/calculators/molarity", json=payload)
    return asyncio.run(send())


@pytest.mark.parametrize("payload, expected", [
    ({"basis": "amount", "quantity": 0.1, "unit": "mol", "volume": 0.5, "volume_unit": "L"}, 0.2),
    ({"basis": "amount", "quantity": 100, "unit": "mmol", "volume": 250, "volume_unit": "mL"}, 0.4),
    ({"basis": "mass", "quantity": 5.844, "unit": "g", "volume": 0.5, "volume_unit": "L", "formula": "NaCl"}, 0.2),
])
def test_molarity_endpoint_returns_expected_concentration(payload, expected):
    response = api_request(payload)
    assert response.status_code == 200
    body = response.json()
    assert body["concentration_mol_l"] == pytest.approx(expected, rel=2e-4)
    assert body["concentration_mmol_l"] == pytest.approx(expected * 1000, rel=2e-4)
    assert body["calculation_steps"]
    assert body["source"]


@pytest.mark.parametrize("payload", [
    {"basis": "amount", "quantity": 1, "unit": "g", "volume": 1, "volume_unit": "L"},
    {"basis": "mass", "quantity": 1, "unit": "g", "volume": 1, "volume_unit": "L"},
    {"basis": "amount", "quantity": 1, "unit": "mol", "volume": 0, "volume_unit": "L"},
    {"basis": "amount", "quantity": 1, "unit": "mol", "volume": 1, "volume_unit": "mL", "unexpected": True},
    {"basis": "unsupported", "quantity": 1, "unit": "mol", "volume": 1, "volume_unit": "L"},
])
def test_molarity_endpoint_rejects_invalid_inputs(payload):
    response = api_request(payload)
    assert response.status_code == 422
    assert "detail" in response.json()
