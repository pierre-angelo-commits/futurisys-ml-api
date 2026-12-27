def test_health_with_database(client):
    response = client.get("/health", headers={"X-API-Key": ""})
    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "environment": "test",
        "model_version": "1.0.0",
        "database_reachable": True,
    }


def test_api_stays_up_without_database(offline_client, employee):
    health = offline_client.get("/health")
    assert health.status_code == 200
    assert health.json()["status"] == "degraded"

    # Pas de prédiction sans trace en base.
    response = offline_client.post("/predictions", json=employee)
    assert response.status_code == 503
    assert response.json() == {"detail": "Base de données indisponible"}


def test_openapi_documents_every_route(offline_client):
    paths = offline_client.get("/openapi.json").json()["paths"]
    assert set(paths) == {
        "/health",
        "/model",
        "/predictions",
        "/predictions/{prediction_id}",
        "/employees/{id_employee}/predictions",
    }
