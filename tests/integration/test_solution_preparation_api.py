"""API integration tests for solution preparation."""
import asyncio

import httpx
import pytest

from src.backend.api.main import app


def post(payload):
    async def send():
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://chemverse.test") as client:
            return await client.post("/api/v1/calculators/solution-preparation", json=payload)
    return asyncio.run(send())


def test_solid_solution_preparation_api():
    response = post({
        "mode": "solid", "target_concentration": 0.1, "target_concentration_unit": "M",
        "final_volume": 1, "final_volume_unit": "L", "formula": "NaCl",
    })
    assert response.status_code == 200
    assert response.json()["required_mass_g"] == pytest.approx(5.8443, abs=0.001)


def test_stock_dilution_api():
    response = post({
        "mode": "dilution", "target_concentration": 0.1, "target_concentration_unit": "M",
        "final_volume": 100, "final_volume_unit": "mL",
        "stock_concentration": 1, "stock_concentration_unit": "M",
    })
    assert response.status_code == 200
    assert response.json()["stock_aliquot_ml"] == pytest.approx(10)


@pytest.mark.parametrize("payload", [
    {"mode": "solid", "target_concentration": 0, "target_concentration_unit": "M", "final_volume": 1, "final_volume_unit": "L", "formula": "NaCl"},
    {"mode": "solid", "target_concentration": 0.1, "target_concentration_unit": "M", "final_volume": 1, "final_volume_unit": "L"},
    {"mode": "dilution", "target_concentration": 0.1, "target_concentration_unit": "M", "final_volume": 100, "final_volume_unit": "mL", "stock_concentration": 1},
    {"mode": "dilution", "target_concentration": 0.1, "target_concentration_unit": "M", "final_volume": 100, "final_volume_unit": "mL", "stock_concentration": 1, "stock_concentration_unit": "M", "unexpected": 1},
])
def test_invalid_payloads_return_422(payload):
    assert post(payload).status_code == 422
