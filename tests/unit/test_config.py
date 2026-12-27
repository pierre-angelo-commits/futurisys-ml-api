import pytest
from pydantic import ValidationError

from futurisys_api.config import Settings

VALID = {
    "api_key": "une-cle-assez-longue",
    "database_url": "postgresql+pg8000://u:motdepasse@h/db",
}


def test_unknown_environment_is_rejected():
    with pytest.raises(ValidationError):
        Settings(_env_file=None, **VALID, environment="staging")


def test_short_api_key_is_rejected():
    with pytest.raises(ValidationError):
        Settings(_env_file=None, **(VALID | {"api_key": "court"}))


def test_secrets_are_masked():
    displayed = repr(Settings(_env_file=None, **VALID))
    assert "motdepasse" not in displayed
    assert "une-cle-assez-longue" not in displayed
