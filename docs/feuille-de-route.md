# Feuille de route

Correspondance entre l'énoncé OpenClassrooms et ce dépôt.

| Étape | Attendu | Où |
|---|---|---|
| 1. Git | Structure, commits, branches, tags, README | Historique, tags, [README](../README.md), [conventions](../CONTRIBUTING.md) |
| 2. CI/CD | Tests automatiques, validation avant fusion, environnements, secrets, déploiement | [`ci.yml`](../.github/workflows/ci.yml), [`deploy.yml`](../.github/workflows/deploy.yml) |
| 3. API | FastAPI, Pydantic, endpoints documentés et testés | [`main.py`](../src/futurisys_api/main.py), [documentation](api.md) |
| 4. PostgreSQL | Script de création, dataset, entrées et sorties tracées, schéma | [`create_db.py`](../scripts/create_db.py), [documentation](base-de-donnees.md) |
| 5. Tests | Unitaires, fonctionnels, cas limites, performances, couverture | [`tests/`](../tests), artefact `coverage` de la CI |
| 6. Documentation | API, modèle, performances, maintenance | [`docs/`](.) |

## Reste à faire

- Support de présentation pour Aurélien.
- Protection de `main` : GitHub la réserve aux dépôts publics ou à GitHub Pro. En attendant, la validation avant fusion repose sur la convention de pull request.
