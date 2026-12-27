"""Création de la base, des tables et du compte applicatif, puis insertion du dataset."""

from sqlalchemy import URL, Connection, Engine, create_engine, func, insert, select, text

from futurisys_api.dataset import load_dataset
from futurisys_api.tables import Base, Employee


def create_database(admin_url: URL) -> None:
    """Crée la base si elle n'existe pas, depuis la base de maintenance `postgres`."""
    server = create_engine(admin_url.set(database="postgres"), isolation_level="AUTOCOMMIT")
    with server.connect() as connection:
        exists = connection.scalar(
            text("SELECT 1 FROM pg_database WHERE datname = :name"), {"name": admin_url.database}
        )
        if not exists:
            name = server.dialect.identifier_preparer.quote_identifier(admin_url.database)
            connection.execute(text(f"CREATE DATABASE {name}"))
    server.dispose()


def grant_app_access(connection: Connection, username: str, password: str) -> None:
    """Le compte de l'API lit le dataset et ajoute des échanges, sans pouvoir les modifier."""
    exists = connection.scalar(
        text("SELECT 1 FROM pg_roles WHERE rolname = :name"), {"name": username}
    )
    # format() échappe l'identifiant (%I) et le mot de passe (%L) côté serveur.
    statement = connection.scalar(
        text("SELECT format(CAST(:model AS text), CAST(:name AS text), CAST(:password AS text))"),
        {
            "model": f"{'ALTER' if exists else 'CREATE'} ROLE %I LOGIN PASSWORD %L",
            "name": username,
            "password": password,
        },
    )
    connection.exec_driver_sql(statement)
    role = connection.dialect.identifier_preparer.quote_identifier(username)
    connection.execute(text(f"GRANT SELECT ON employees TO {role}"))
    connection.execute(text(f"GRANT SELECT, INSERT ON model_inputs, model_outputs TO {role}"))


def insert_dataset(connection: Connection) -> int:
    """Insère le dataset si la table est vide. Renvoie le nombre de lignes ajoutées."""
    if connection.scalar(select(func.count()).select_from(Employee)):
        return 0
    rows = load_dataset().to_dict("records")
    connection.execute(insert(Employee), rows)
    return len(rows)


def bootstrap(admin_url: URL, app_url: URL) -> int:
    """Prépare toute la base. Peut être relancé sans risque : rien n'est supprimé."""
    if admin_url.username == app_url.username:
        raise ValueError("DATABASE_URL doit utiliser un autre compte que ADMIN_DATABASE_URL")
    create_database(admin_url)
    engine: Engine = create_engine(admin_url)
    try:
        with engine.begin() as connection:
            Base.metadata.create_all(connection)
            grant_app_access(connection, app_url.username, app_url.password)
            return insert_dataset(connection)
    finally:
        engine.dispose()
