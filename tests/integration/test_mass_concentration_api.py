"""API integration tests for mass-concentration calculations."""
import asyncio

import httpx
import pytest

from src.backend.api.main import app


def post(payload):
    async def send():
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://chemverse.test") as client:
            return await client.post("/api/v1/calculators/mass-concentration", json=payload)
    return asyncio.run(send())


def test_mass_concentration_api_returns_equivalent_units():
    response = post({
        "solute_mass": 5, "solute_mass_unit": "mg",
        "solution_volume": 2, "solution_volume_unit": "L",
    })
    assert response.status_code == 200
    data = response.json()
    assert data["concentration_mg_l"] == pytest.approx(2.5)
    assert data["concentration_ug_l"] == pytest.approx(2500)
    assert data["concentration_g_l"] == pytest.approx(0.0025)
    assert data["concentration_kg_m3"] == pytest.approx(0.0025)


@pytest.mark.parametrize("payload", [
    {"solute_mass": 0, "solute_mass_unit": "mg", "solution_volume": 1, "solution_volume_unit": "L"},
    {"solute_mass": 1, "solute_mass_unit": "invalid", "solution_volume": 1, "solution_volume_unit": "L"},
    {"solute_mass": 1, "solute_mass_unit": "mg", "solution_volume": 1, "solution_volume_unit": "kg"},
    {"solute_mass": 1, "solute_mass_unit": "mg", "solution_volume": 1, "solution_volume_unit": "L", "extra": 1},
])
def test_invalid_mass_concentration_payload_returns_422(payload):
    assert post(payload).status_code == 422
