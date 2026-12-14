"""Integration tests for the molecular-weight HTTP endpoint."""
import asyncio

import httpx
import pytest

from src.backend.api.main import app


def api_request(method: str, path: str, json: dict | None = None) -> httpx.Response:
    """Send an in-process ASGI request without starting a network server."""
    async def send() -> httpx.Response:
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(
            transport=transport,
            base_url="http://chemverse.test",
        ) as client:
            return await client.request(method, path, json=json)

    return asyncio.run(send())


def test_health_endpoint():
    response = api_request("GET", "/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


@pytest.mark.parametrize(
    ("formula", "expected"),
    [
        ("H2O", 18.015),
        ("Ca(OH)2", 74.092),
        ("CuSO4·5H2O", 249.684),
    ],
)
def test_molecular_weight_endpoint_returns_auditable_result(formula, expected):
    response = api_request(
        "POST",
        "/api/v1/calculators/molecular-weight",
        {"formula": formula},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["formula"] == formula
    assert body["molar_mass_g_mol"] == pytest.approx(expected, abs=0.01)
    assert body["unit"] == "g/mol"
    assert body["element_counts"]
    assert body["atomic_weight_contributions"]
    assert body["calculation_steps"][-1].startswith("Total molar mass")
    assert body["atomic_weight_source"].startswith("RDKit periodic table")


@pytest.mark.parametrize("formula", ["", "Xx2", "H2O)", "NaCl+"])
def test_invalid_formula_returns_422(formula):
    response = api_request(
        "POST",
        "/api/v1/calculators/molecular-weight",
        {"formula": formula},
    )
    assert response.status_code == 422
    assert "detail" in response.json()


def test_extra_request_fields_are_rejected():
    response = api_request(
        "POST",
        "/api/v1/calculators/molecular-weight",
        {"formula": "H2O", "override_molar_mass": 1},
    )
    assert response.status_code == 422


def test_missing_formula_is_rejected():
    response = api_request(
        "POST",
        "/api/v1/calculators/molecular-weight",
        {},
    )
    assert response.status_code == 422
