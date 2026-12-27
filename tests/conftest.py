"""Prépare une base PostgreSQL dédiée aux tests : la base de travail n'est jamais touchée."""

import os

import pytest
from dotenv import dotenv_values
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, make_url, text

from futurisys_api.bootstrap import bootstrap
from futurisys_api.config import get_settings
from futurisys_api.database import make_engine
from futurisys_api.main import app
from futurisys_api.schemas import EXAMPLE

TEST_DATABASE = "futurisys_test"
API_KEY = "cle-reservee-aux-tests"


@pytest.fixture(scope="session")
def database_urls():
    values = {**dotenv_values(".env"), **os.environ}
    if not values.get("ADMIN_DATABASE_URL"):
        if os.getenv("CI"):
            pytest.fail("ADMIN_DATABASE_URL est obligatoire dans la CI")
        pytest.skip("PostgreSQL n'est pas configuré (ADMIN_DATABASE_URL)")
    admin = make_url(values["ADMIN_DATABASE_URL"]).set(database=TEST_DATABASE)
    # Compte distinct de celui de l'API : les tests ne changent pas son mot de passe.
    application = admin.set(username="futurisys_test_api", password="mot%de'passe")

    server = create_engine(admin.set(database="postgres"), isolation_level="AUTOCOMMIT")
    with server.connect() as connection:
        connection.execute(text(f"DROP DATABASE IF EXISTS {TEST_DATABASE} WITH (FORCE)"))
    server.dispose()
    assert bootstrap(admin, application) == 1470
    return admin, application


@pytest.fixture
def app_engine(database_urls):
    engine = make_engine(database_urls[1].render_as_string(hide_password=False))
    yield engine
    engine.dispose()


@pytest.fixture
def start_api(monkeypatch):
    """Démarre l'API avec la configuration voulue."""
    clients = []

    def start(database_url: str, **client_options) -> TestClient:
        monkeypatch.setenv("ENVIRONMENT", "test")
        monkeypatch.setenv("API_KEY", API_KEY)
        monkeypatch.setenv("DATABASE_URL", database_url)
        get_settings.cache_clear()
        client = TestClient(app, headers={"X-API-Key": API_KEY}, **client_options)
        client.__enter__()
        clients.append(client)
        return client

    yield start
    for client in clients:
        client.__exit__(None, None, None)
    get_settings.cache_clear()


@pytest.fixture
def client(start_api, database_urls):
    return start_api(
        database_urls[1].render_as_string(hide_password=False), raise_server_exceptions=False
    )


@pytest.fixture
def offline_client(start_api):
    return start_api("postgresql+pg8000://u:p@127.0.0.1:1/absente")


@pytest.fixture
def employee():
    return dict(EXAMPLE)
