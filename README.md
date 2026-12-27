# Futurisys ML API

API FastAPI qui estime le risque de départ d'un employé. Elle expose le modèle de classification du projet TechNova et enregistre chaque échange dans PostgreSQL.

```mermaid
flowchart LR
    client[Client] -->|clé d'API| api[API FastAPI]
    api -->|1. entrée| db[(PostgreSQL)]
    db -->|2. relecture| model[Modèle scikit-learn]
    model -->|3. sortie| db
    api -->|4. réponse| client
```

| Documentation | |
|---|---|
| [API](docs/api.md) | Routes, exemples, validation, erreurs |
| [Modèle](docs/modele.md) | Performances, limites, mise à jour |
| [Base de données](docs/base-de-donnees.md) | Schéma, traçabilité, droits d'accès |
| [Contribuer](CONTRIBUTING.md) | Branches, commits, standards de code et de ML |

## Installation

Prérequis : Python 3.12 et [uv](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/pierre-angelo-commits/futurisys-ml-api.git
cd futurisys-ml-api
uv sync
```

Sans uv, dans un environnement virtuel : `pip install -r requirements-dev.txt` puis `pip install --no-deps -e .`, et retirer `uv run` des commandes suivantes.

### PostgreSQL

**Serveur existant** : copier `.env.example` en `.env`, le compléter, puis passer à la création de la base.

**Windows, sans droits administrateur** : extraire l'[archive zip officielle de PostgreSQL 17](https://www.enterprisedb.com/download-postgresql-binaries) dans `%LOCALAPPDATA%\futurisys-postgres`, puis :

```bash
uv run python scripts/postgres_local.py start
```

Au premier lancement, cette commande crée aussi `.env` avec des secrets aléatoires. Elle est à relancer après chaque redémarrage du PC.

### Création de la base

```bash
uv run python scripts/create_db.py
```

Crée la base, les tables et le compte de l'API, puis insère les 1 470 employés.

## Utilisation

```bash
uv run python -m uvicorn futurisys_api.main:app
```

Ouvrir http://127.0.0.1:8000/docs, cliquer sur **Authorize** et saisir la valeur `API_KEY` du fichier `.env`.

En ligne de commande, dans un autre terminal :

```bash
uv run python scripts/query_db.py predire 1 2 4
uv run python scripts/query_db.py resume
```

## Tests

```bash
uv run python -m pytest --cov-report=html
```

Le rapport de couverture s'ouvre avec `htmlcov/index.html`. Les tests utilisent une base séparée, `futurisys_test`, recréée à chaque fois. Sans PostgreSQL configuré, les tests qui en dépendent sont ignorés.

La forme `python -m` évite le blocage des lanceurs `.exe` par Smart App Control sous Windows.

## Déploiement

Le déploiement est local, comme l'énoncé l'autorise.

**Avec Python** : les étapes ci-dessus, avec `ENVIRONMENT=prod` dans `.env`.

**Avec Docker** : définir `POSTGRES_PASSWORD`, `API_DB_PASSWORD` et `API_KEY` dans l'environnement ou dans `.env`, puis :

```bash
docker compose up --build
```

### CI/CD

| Événement | Actions |
|---|---|
| Push sur une branche, pull request | Lint, tests avec PostgreSQL, couverture d'au moins 90 % |
| Push sur `main` | Idem, puis démarrage de l'image Docker et vraie prédiction |
| Tag `v*` | Idem, puis publication de l'image sur GitHub Container Registry |

La branche `main` est protégée : un commit n'y entre que si les tests ont réussi, et son historique ne peut pas être réécrit.

L'image est publiée sous `ghcr.io/pierre-angelo-commits/futurisys-ml-api/api`. Elle est privée : sans accès, la construire avec `docker compose up --build`.

| Environnement | Où | Secrets |
|---|---|---|
| `dev` | Poste local | Fichier `.env`, jamais versionné |
| `test` | Tests, en local et dans la CI | Valeurs jetables |
| `prod` | Docker | Environnement GitHub `production` |

## Sécurité

- Toutes les routes sauf `/health` et la documentation exigent l'en-tête `X-API-Key`.
- L'API utilise un compte PostgreSQL qui ne peut ni modifier ni supprimer de données.
- Les secrets sont masqués dans la configuration, et les erreurs de base ne renvoient aucun détail.
- L'API n'écoute que sur la machine locale. Une exposition sur Internet demanderait HTTPS et une limite de débit.

Pour changer la clé d'API, modifier `API_KEY` dans `.env` et redémarrer l'API. Pour changer le mot de passe du compte `futurisys_api`, modifier `DATABASE_URL`, relancer `create_db.py`, puis redémarrer l'API.

## Versions

| Version | Contenu |
|---|---|
| `v1.0.1` | Image Docker publiée sous son propre nom |
| `v1.0.0` | Modèle d'attrition, API de prédiction, PostgreSQL, tests, déploiement et documentation |
| `v0.1.0` | Socle technique : structure, CI et route `/health` |

La version du modèle est indépendante : elle figure dans `models/model.json` et dans chaque prédiction.

## Structure

```
src/futurisys_api/   API, modèle et accès à la base
scripts/             création de la base, entraînement, interrogation
tests/               tests unitaires et fonctionnels
data/raw/            dataset (3 extraits RH)
data/exemples/       exemples d'échanges avec le modèle
models/              modèle entraîné et ses métadonnées
docs/                documentation
```

## Choix techniques

- **FastAPI et Pydantic** : validation et documentation issues d'une même définition.
- **Prétraitement inclus dans le modèle** : impossible d'encoder différemment à l'entraînement et en production.
- **pg8000** : connecteur PostgreSQL en Python pur, qui fonctionne avec Smart App Control.
- **scikit-learn 1.9.1**, figé : version utilisée pour le projet TechNova.
