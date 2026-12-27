from uuid import UUID, uuid4

import pytest
from sqlalchemy.orm import Session

from futurisys_api.features import FEATURES
from futurisys_api.tables import ModelInput, ModelOutput


def count(engine, table) -> int:
    with Session(engine) as session:
        return session.query(table).count()


def test_prediction_is_returned_and_stored(client, app_engine, employee):
    response = client.post("/predictions", json=employee)
    assert response.status_code == 201
    body = response.json()
    assert 0 <= body["probabilite_depart"] <= 1
    assert body["risque_depart"] is (body["probabilite_depart"] >= body["seuil"])
    assert body["id_employee"] is None

    with Session(app_engine) as session:
        entry = session.get(ModelInput, UUID(body["id"]))
        assert {name: getattr(entry, name) for name in FEATURES} == employee
        assert entry.output.probabilite_depart == body["probabilite_depart"]
        assert entry.output.version_modele == "1.0.0"


def test_known_employee_gets_the_same_result_as_manual_input(client, employee):
    # L'exemple de la documentation est l'employé n° 1 du dataset.
    known = client.post("/employees/1/predictions").json()
    manual = client.post("/predictions", json=employee).json()
    assert known["id_employee"] == 1
    assert known["probabilite_depart"] == manual["probabilite_depart"]


def test_history_returns_input_and_output(client, employee):
    created = client.post("/predictions", json=employee).json()
    detail = client.get(f"/predictions/{created['id']}").json()
    assert detail == created | {"entree": employee}

    latest = client.get("/predictions", params={"limit": 1}).json()
    assert latest == [created]


def test_unknown_resources_return_404(client):
    assert client.post("/employees/3/predictions").status_code == 404
    assert client.get(f"/predictions/{uuid4()}").status_code == 404


@pytest.mark.parametrize("limit", [0, 101, "abc"])
def test_invalid_limit_returns_422(client, limit):
    assert client.get("/predictions", params={"limit": limit}).status_code == 422


def test_invalid_input_returns_422_and_stores_nothing(client, app_engine, employee):
    before = count(app_engine, ModelInput)
    response = client.post("/predictions", json=employee | {"age": 12})
    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", "age"]
    assert count(app_engine, ModelInput) == before


def test_inconsistent_seniority_returns_422(client, employee):
    response = client.post("/predictions", json=employee | {"annees_dans_l_entreprise": 30})
    assert response.status_code == 422
    assert "annee_experience_totale" in response.json()["detail"][0]["msg"]


def test_model_failure_keeps_the_request_traced(client, app_engine, employee, monkeypatch):
    def fail(self, features):
        raise RuntimeError("modèle en panne")

    monkeypatch.setattr("futurisys_api.prediction.Model.predict", fail)
    inputs, outputs = count(app_engine, ModelInput), count(app_engine, ModelOutput)
    assert client.post("/predictions", json=employee).status_code == 500
    assert count(app_engine, ModelInput) == inputs + 1
    assert count(app_engine, ModelOutput) == outputs


def test_model_info(client):
    body = client.get("/model").json()
    assert body["version"] == "1.0.0"
    assert body["metriques_test"]["rappel"] == pytest.approx(0.74, abs=0.005)


@pytest.mark.parametrize("key", ["", "mauvaise-cle", "clé-accentuée".encode()])
@pytest.mark.parametrize(
    ("method", "path"),
    [
        ("GET", "/model"),
        ("GET", "/predictions"),
        ("GET", f"/predictions/{uuid4()}"),
        ("POST", "/predictions"),
        ("POST", "/employees/1/predictions"),
    ],
)
def test_protected_routes_require_a_valid_key(offline_client, method, path, key, employee):
    body = {"json": employee} if path == "/predictions" and method == "POST" else {}
    response = offline_client.request(method, path, headers={"X-API-Key": key}, **body)
    assert response.status_code == 401
