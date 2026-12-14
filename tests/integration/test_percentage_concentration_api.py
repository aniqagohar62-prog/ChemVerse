"""Integration tests for percentage-concentration API."""
import asyncio
import httpx
import pytest

from src.backend.api.main import app


def api_request(payload):
    async def send():
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://chemverse.test") as client:
            return await client.post("/api/v1/calculators/percentage-concentration", json=payload)
    return asyncio.run(send())


@pytest.mark.parametrize("payload,expected", [
    ({"concentration_type":"w_w","solute_quantity":10,"solute_unit":"g","solution_quantity":100,"solution_unit":"g"},10),
    ({"concentration_type":"w_v","solute_quantity":5,"solute_unit":"g","solution_quantity":100,"solution_unit":"mL"},5),
    ({"concentration_type":"v_v","solute_quantity":10,"solute_unit":"mL","solution_quantity":100,"solution_unit":"mL"},10),
])
def test_percentage_concentration_api_known_examples(payload, expected):
    response = api_request(payload)
    assert response.status_code == 200
    assert response.json()["percentage"] == pytest.approx(expected)


def test_percentage_concentration_api_rejects_invalid_payload():
    response = api_request({
        "concentration_type":"w_w","solute_quantity":101,"solute_unit":"g",
        "solution_quantity":100,"solution_unit":"g",
    })
    assert response.status_code == 422
    response = api_request({
        "concentration_type":"w_v","solute_quantity":1,"solute_unit":"g",
        "solution_quantity":1,"solution_unit":"kg",
    })
    assert response.status_code == 422
