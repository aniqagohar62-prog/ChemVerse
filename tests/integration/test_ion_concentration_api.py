"""API integration tests for hydrogen- and hydroxide-ion concentration."""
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
    ("/api/v1/calculators/hydrogen-ion-concentration", 1e-3),
    ("/api/v1/calculators/hydroxide-ion-concentration", 1e-3),
])
def test_ion_concentration_endpoints(path, expected):
    response = post(path, {"value": 3})
    assert response.status_code == 200
    body = response.json()
    assert body["concentration_mol_l"] == pytest.approx(expected)
    assert body["concentration_mmol_l"] == pytest.approx(expected * 1e3)
    assert len(body["calculation_steps"]) == 4
    assert body["notes"]


@pytest.mark.parametrize("path,payload", [
    ("/api/v1/calculators/hydrogen-ion-concentration", {"value": "not a number"}),
    ("/api/v1/calculators/hydroxide-ion-concentration", {"value": "Infinity"}),
    ("/api/v1/calculators/hydrogen-ion-concentration", {"value": 7, "extra": True}),
    ("/api/v1/calculators/hydroxide-ion-concentration", {"value": 10000}),
])
def test_invalid_ion_concentration_requests_return_422(path, payload):
    assert post(path, payload).status_code == 422
