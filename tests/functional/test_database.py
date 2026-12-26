import os

import pytest

from futurisys_api.config import Settings
from futurisys_api.database import is_reachable, make_engine


def test_postgresql_is_reachable():
    url = Settings().database_url
    if url is None and not os.getenv("CI"):
        pytest.skip("DATABASE_URL non défini : PostgreSQL local pas encore branché")
    assert url is not None
    assert is_reachable(make_engine(url.get_secret_value()))
