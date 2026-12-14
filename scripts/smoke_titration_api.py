from fastapi.testclient import TestClient
from src.backend.api.main import app

client = TestClient(app)
cases = {
    "acid-base": {"analyte_concentration":0.1,"analyte_concentration_unit":"M","analyte_volume":25,"analyte_volume_unit":"mL","titrant_concentration":0.1,"titrant_concentration_unit":"M","analyte_equivalence_factor":1,"titrant_equivalence_factor":1,"titrant_added_volume":25,"titrant_added_volume_unit":"mL"},
    "molarity": {"amount":2,"amount_unit":"mmol","solution_volume":100,"volume_unit":"mL"},
    "normality": {"molarity":0.1,"molarity_unit":"M","n_factor":2},
    "equivalent-weight": {"formula":"H2SO4","n_factor":2},
    "endpoint-analysis": {"analyte_concentration":0.1,"analyte_concentration_unit":"M","analyte_volume":25,"analyte_volume_unit":"mL","titrant_concentration":0.1,"titrant_concentration_unit":"M","endpoint_volume":25.1,"endpoint_volume_unit":"mL"},
    "curve": {"curve_type":"strong_acid_strong_base","analyte_concentration":0.1,"analyte_concentration_unit":"M","analyte_volume":25,"analyte_volume_unit":"mL","titrant_concentration":0.1,"titrant_concentration_unit":"M","points":81},
    "unknown-concentration": {"titrant_concentration":0.1,"titrant_concentration_unit":"M","titrant_volume":20,"titrant_volume_unit":"mL","analyte_volume":25,"analyte_volume_unit":"mL","analyte_equivalence_factor":1,"titrant_equivalence_factor":1},
}
for name, body in cases.items():
    response = client.post(f"/api/v1/calculators/titration/{name}", json=body)
    assert response.status_code == 200, (name, response.status_code, response.text)
    payload = response.json()
    assert "result" in payload and "calculation_steps" in payload and "notes" in payload
    print(name, response.status_code, "OK")
