import pytest
from fastapi.testclient import TestClient

from futurisys_api.config import Settings, get_settings
from futurisys_api.main import app


@pytest.fixture
def client_with():
    def build(**values):
        app.dependency_overrides[get_settings] = lambda: Settings(_env_file=None, **values)
        return TestClient(app)

    yield build
    app.dependency_overrides.clear()


def test_health_when_nothing_is_plugged_in(client_with, tmp_path, monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    client = client_with(environment="test", model_path=tmp_path / "absent.joblib")
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "environment": "test",
        "model_present": False,
        "database_reachable": False,
    }


def test_health_detects_model_file(client_with, tmp_path):
    model = tmp_path / "model.joblib"
    model.touch()
    assert client_with(model_path=model).get("/health").json()["model_present"] is True


def test_health_survives_unreachable_database(client_with):
    client = client_with(database_url="postgresql+pg8000://u:p@127.0.0.1:1/db")
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["database_reachable"] is False
