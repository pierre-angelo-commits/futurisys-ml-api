"""Connexion à PostgreSQL. Les tables seront définies une fois le dataset disponible."""

from sqlalchemy import Engine, create_engine, text
from sqlalchemy.exc import SQLAlchemyError


def make_engine(database_url: str, timeout: float = 60) -> Engine:
    """Crée le moteur. pg8000 applique `timeout` (en secondes) à la connexion et aux requêtes."""
    return create_engine(database_url, pool_pre_ping=True, connect_args={"timeout": timeout})


def is_reachable(engine: Engine) -> bool:
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
    except SQLAlchemyError:
        return False
    return True
