"""API integration tests for mole fractions."""
import asyncio
import httpx
import pytest

from src.backend.api.main import app


def post(payload):
    async def send():
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://chemverse.test") as client:
            return await client.post("/api/v1/calculators/mole-fraction", json=payload)
    return asyncio.run(send())


def test_binary_mole_fraction_api():
    response = post({"components":[
        {"name":"A","amount":3,"unit":"mol"},
        {"name":"B","amount":1,"unit":"mol"},
    ]})
    assert response.status_code == 200
    data = response.json()
    assert [x["mole_fraction"] for x in data["components"]] == pytest.approx([0.75, 0.25])
    assert data["fraction_sum"] == pytest.approx(1.0)


def test_multicomponent_api_unit_conversion():
    response = post({"components":[
        {"name":"A","amount":1,"unit":"mol"},
        {"name":"B","amount":500,"unit":"mmol"},
        {"name":"C","amount":250000,"unit":"umol"},
    ]})
    assert response.status_code == 200
    assert [x["amount_mol"] for x in response.json()["components"]] == pytest.approx([1, .5, .25])


@pytest.mark.parametrize("payload", [
    {"components":[{"name":"A","amount":1,"unit":"mol"}]},
    {"components":[{"name":"A","amount":1,"unit":"mol"},{"name":"B","amount":0,"unit":"mol"}]},
    {"components":[{"name":"A","amount":1,"unit":"g"},{"name":"B","amount":1,"unit":"mol"}]},
    {"components":[{"name":"A","amount":1,"unit":"mol"},{"name":"A","amount":2,"unit":"mol"}]},
    {"components":[{"name":"A","amount":1,"unit":"mol"},{"name":"B","amount":2,"unit":"mol"}],"unexpected":True},
])
def test_invalid_payloads_return_422(payload):
    response = post(payload)
    assert response.status_code == 422
