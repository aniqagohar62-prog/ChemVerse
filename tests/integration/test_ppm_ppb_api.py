"""API integration tests for ppm/ppb calculations."""
import asyncio
import httpx
import pytest

from src.backend.api.main import app


def post(payload):
    async def send():
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://chemverse.test") as client:
            return await client.post("/api/v1/calculators/ppm-ppb", json=payload)
    return asyncio.run(send())


def test_ppm_ppb_mass_fraction_api():
    response = post({
        "basis":"mass_fraction", "solute_mass":1, "solute_mass_unit":"mg",
        "sample_quantity":1, "sample_unit":"kg",
    })
    assert response.status_code == 200
    data = response.json()
    assert data["ppm"] == pytest.approx(1)
    assert data["ppb"] == pytest.approx(1000)


def test_mass_volume_api_does_not_claim_ppm_without_density():
    response = post({
        "basis":"mass_volume", "solute_mass":5, "solute_mass_unit":"mg",
        "sample_quantity":2, "sample_unit":"L",
    })
    assert response.status_code == 200
    data = response.json()
    assert data["concentration_mg_l"] == pytest.approx(2.5)
    assert data["concentration_ug_l"] == pytest.approx(2500)
    assert data["ppm"] is None and data["ppb"] is None


@pytest.mark.parametrize("payload", [
    {"basis":"mass_fraction","solute_mass":1,"solute_mass_unit":"mg","sample_quantity":1,"sample_unit":"L"},
    {"basis":"mass_volume","solute_mass":1,"solute_mass_unit":"mg","sample_quantity":1,"sample_unit":"kg"},
    {"basis":"mass_fraction","solute_mass":-1,"solute_mass_unit":"mg","sample_quantity":1,"sample_unit":"kg"},
    {"basis":"mass_fraction","solute_mass":1,"solute_mass_unit":"mg","sample_quantity":1,"sample_unit":"kg","extra":True},
    {"basis":"mass_fraction","solute_mass":2,"solute_mass_unit":"g","sample_quantity":1,"sample_unit":"g"},
])
def test_invalid_ppm_ppb_payload_returns_422(payload):
    assert post(payload).status_code == 422
