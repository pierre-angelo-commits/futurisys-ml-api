# Futurisys ML API

API FastAPI exposant un modèle de machine learning, avec traçabilité des échanges dans PostgreSQL.

> **État :** socle technique. Le modèle, les tables et l'endpoint de prédiction arrivent avec les données du projet précédent. Voir la [feuille de route](docs/feuille-de-route.md).

## Installation

Prérequis : Python 3.12, [uv](https://docs.astral.sh/uv/) et PostgreSQL.

```bash
uv sync
cp .env.example .env
```

Créer une base PostgreSQL `futurisys`, puis renseigner `DATABASE_URL` dans `.env` :

```
DATABASE_URL=postgresql+pg8000://UTILISATEUR:MOT_DE_PASSE@localhost:5432/futurisys
```

Le fichier `.env` n'est jamais versionné.

Sans uv, dans un environnement virtuel : `pip install -r requirements.txt` puis `pip install --no-deps -e .`

## Utilisation

```bash
uv run python -m uvicorn futurisys_api.main:app --reload
```

- Documentation interactive : http://127.0.0.1:8000/docs
- État des branchements (modèle et base) : http://127.0.0.1:8000/health

## Tests

```bash
uv run python -m pytest
```

La forme `python -m` évite le blocage des lanceurs `.exe` par le contrôle d'application de Windows.

Le test de connexion à PostgreSQL est ignoré en local tant que `DATABASE_URL` n'est pas défini. Il est toujours exécuté dans la CI.

## Structure

```
src/futurisys_api/   code de l'API
tests/               tests unitaires et fonctionnels
scripts/             création et alimentation de la base (à venir)
data/  models/       dataset et modèle, non versionnés
docs/                documentation
```

Conventions de travail : [CONTRIBUTING.md](CONTRIBUTING.md).
