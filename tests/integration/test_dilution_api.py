"""API integration tests for dilution calculations."""
import asyncio
import httpx
import pytest
from src.backend.api.main import app


def api_request(payload):
    async def send():
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://chemverse.test") as client:
            return await client.post("/api/v1/calculators/dilution", json=payload)
    return asyncio.run(send())


@pytest.mark.parametrize("payload, expected, unit", [
    ({"solve_for": "c2", "c1": 1, "v1": 10, "c2": None, "v2": 100, "concentration_unit": "M", "volume_unit": "mL"}, 0.1, "M"),
    ({"solve_for": "v2", "c1": 2, "v1": 5, "c2": 0.5, "v2": None, "concentration_unit": "M", "volume_unit": "mL"}, 20, "mL"),
    ({"solve_for": "v1", "c1": 1, "v1": None, "c2": 0.2, "v2": 50, "concentration_unit": "M", "volume_unit": "mL"}, 10, "mL"),
    ({"solve_for": "c1", "c1": None, "v1": 10, "c2": 0.1, "v2": 100, "concentration_unit": "M", "volume_unit": "mL"}, 1, "M"),
])
def test_dilution_endpoint_solves_each_variable(payload, expected, unit):
    response = api_request(payload)
    assert response.status_code == 200
    body = response.json()
    assert body["solved_value"] == pytest.approx(expected)
    assert body["solved_unit"] == unit
    assert body["calculation_steps"]
    assert body["notes"]


@pytest.mark.parametrize("payload", [
    {"solve_for": "c2", "c1": 1, "v1": 10, "c2": 0.1, "v2": 100},
    {"solve_for": "c2", "c1": 1, "v1": 10, "c2": None, "v2": None},
    {"solve_for": "c2", "c1": 1, "v1": 10, "c2": None, "v2": 100, "unexpected": True},
    {"solve_for": "c2", "c1": -1, "v1": 10, "c2": None, "v2": 100},
    {"solve_for": "bad", "c1": 1, "v1": 10, "c2": None, "v2": 100},
])
def test_dilution_endpoint_rejects_invalid_payloads(payload):
    response = api_request(payload)
    assert response.status_code == 422
    assert "detail" in response.json()
