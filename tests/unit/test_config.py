import pytest
from pydantic import ValidationError

from futurisys_api.config import Settings


def test_unknown_environment_is_rejected():
    with pytest.raises(ValidationError):
        Settings(_env_file=None, environment="staging")


def test_database_url_is_masked():
    settings = Settings(_env_file=None, database_url="postgresql+pg8000://u:motdepasse@h/db")
    assert "motdepasse" not in repr(settings)
