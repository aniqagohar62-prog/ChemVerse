"""Integration tests for the normality API endpoint."""
import asyncio
import httpx
import pytest

from src.backend.api.main import app


def api_request(payload):
    async def send():
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://chemverse.test") as client:
            return await client.post("/api/v1/calculators/normality", json=payload)
    return asyncio.run(send())


def test_normality_endpoint_amount_path():
    response = api_request({
        "basis": "amount", "quantity": 0.1, "unit": "mol",
        "n_factor": 2, "volume": 1, "volume_unit": "L",
    })
    assert response.status_code == 200
    payload = response.json()
    assert payload["normality_eq_l"] == pytest.approx(0.2)
    assert payload["normality_meq_l"] == pytest.approx(200)
    assert payload["n_factor"] == 2


def test_normality_endpoint_mass_path():
    response = api_request({
        "basis": "mass", "quantity": 5.844, "unit": "g",
        "formula": "NaCl", "n_factor": 1, "volume": 1, "volume_unit": "L",
    })
    assert response.status_code == 200
    assert response.json()["normality_eq_l"] == pytest.approx(0.1, rel=2e-3)


def test_normality_endpoint_rejects_invalid_payloads():
    response = api_request({
        "basis": "amount", "quantity": 1, "unit": "mol",
        "n_factor": 0, "volume": 1, "volume_unit": "L",
    })
    assert response.status_code == 422
    response = api_request({
        "basis": "mass", "quantity": 1, "unit": "g",
        "n_factor": 1, "volume": 1, "volume_unit": "L",
    })
    assert response.status_code == 422
