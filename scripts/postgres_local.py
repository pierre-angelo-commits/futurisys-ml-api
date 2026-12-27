"""Démarre ou arrête un PostgreSQL portable sous Windows, sans droits administrateur.

Usage : python scripts/postgres_local.py start | stop | status

Attend les binaires officiels (archive zip EDB) dans %LOCALAPPDATA%/futurisys-postgres/pgsql.
Au premier démarrage, crée le serveur et un fichier .env avec des secrets aléatoires.
"""

import os
import secrets
import subprocess
import sys
import tempfile
from pathlib import Path

HOME = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "futurisys-postgres"
BIN = HOME / "pgsql" / "bin"
DATA = HOME / "data"
ENV_FILE = Path(".env")


def pg_ctl(*arguments: str) -> int:
    command = [BIN / "pg_ctl", "-D", DATA, *arguments]
    # Sans cette redirection, le serveur garderait le terminal ouvert.
    quiet = {"stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL}
    return subprocess.run(command, **(quiet if arguments[0] == "start" else {})).returncode


def initialise() -> None:
    if ENV_FILE.exists():
        raise SystemExit("Un fichier .env existe déjà : le déplacer avant de créer le serveur.")
    admin, app = secrets.token_hex(16), secrets.token_hex(16)
    with tempfile.TemporaryDirectory() as directory:
        password_file = Path(directory) / "password"
        password_file.write_text(admin, encoding="ascii")
        subprocess.run(
            [BIN / "initdb", "-D", DATA, "-U", "postgres", "-E", "UTF8", "--locale=C"]
            + ["--auth=scram-sha-256", f"--pwfile={password_file}"],
            check=True,
            stdout=subprocess.DEVNULL,
        )
    host = "localhost:5432/futurisys"
    ENV_FILE.write_text(
        "ENVIRONMENT=dev\n"
        "MODEL_PATH=models/model.joblib\n"
        f"API_KEY={secrets.token_hex(24)}\n"
        f"DATABASE_URL=postgresql+pg8000://futurisys_api:{app}@{host}\n"
        f"ADMIN_DATABASE_URL=postgresql+pg8000://postgres:{admin}@{host}\n",
        encoding="utf-8",
    )
    print("Serveur créé et secrets enregistrés dans .env")


def main() -> int:
    action = sys.argv[1] if len(sys.argv) == 2 else ""
    if action not in {"start", "stop", "status"}:
        raise SystemExit(__doc__)
    if action != "start":
        return pg_ctl(action)
    if not DATA.exists():
        initialise()
    code = pg_ctl("start", "-w", "-l", str(HOME / "postgres.log"), "-o", "-h localhost")
    print("PostgreSQL démarré" if code == 0 else f"Échec : voir {HOME / 'postgres.log'}")
    return code


if __name__ == "__main__":
    raise SystemExit(main())
