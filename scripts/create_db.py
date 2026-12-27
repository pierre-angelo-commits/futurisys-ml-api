"""Crée la base PostgreSQL, les tables et le compte applicatif, puis insère le dataset.

Usage : python scripts/create_db.py
Lit ADMIN_DATABASE_URL et DATABASE_URL (environnement ou .env). Relançable sans risque.
"""

from sqlalchemy import make_url

from futurisys_api.bootstrap import bootstrap
from futurisys_api.config import get_settings


def main() -> None:
    settings = get_settings()
    if settings.admin_database_url is None:
        raise SystemExit("ADMIN_DATABASE_URL n'est pas défini")
    app_url = make_url(settings.database_url.get_secret_value())
    inserted = bootstrap(make_url(settings.admin_database_url.get_secret_value()), app_url)
    print(f"Base « {app_url.database} » prête, {inserted} employés insérés.")


if __name__ == "__main__":
    main()
