"""API integration tests for pH and pOH endpoints."""
import asyncio

import httpx
import pytest

from src.backend.api.main import app


def post(path, payload):
    async def send():
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://chemverse.test") as client:
            return await client.post(path, json=payload)
    return asyncio.run(send())


@pytest.mark.parametrize("path,expected", [
    ("/api/v1/calculators/ph", 3.0),
    ("/api/v1/calculators/poh", 3.0),
])
def test_ph_and_poh_endpoints(path, expected):
    response = post(path, {"concentration": 1e-3, "unit": "M"})
    assert response.status_code == 200
    body = response.json()
    assert body["calculated_value"] == pytest.approx(expected)
    assert body["ion_concentration_mol_l"] == pytest.approx(1e-3)
    assert body["calculation_steps"]
    assert body["notes"]


@pytest.mark.parametrize("path,payload", [
    ("/api/v1/calculators/ph", {"concentration": 0, "unit": "M"}),
    ("/api/v1/calculators/ph", {"concentration": 1, "unit": "bad"}),
    ("/api/v1/calculators/poh", {"concentration": -1, "unit": "M"}),
    ("/api/v1/calculators/poh", {"concentration": 1, "unit": "bad"}),
    ("/api/v1/calculators/ph", {"concentration": 1, "unit": "M", "extra": True}),
])
def test_invalid_ph_poh_payloads_return_422(path, payload):
    assert post(path, payload).status_code == 422
