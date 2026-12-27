# Feuille de route

Correspondance entre l'énoncé OpenClassrooms et ce dépôt. Les six étapes sont réalisées, version actuelle : `v1.0.1`.

| Étape | Attendu | Où |
|---|---|---|
| 1. Git | Structure, commits, branches, tags, README | Historique, tags, [README](../README.md), [conventions](../CONTRIBUTING.md) |
| 2. CI/CD | Tests automatiques, validation avant fusion, environnements, secrets, déploiement | [`ci.yml`](../.github/workflows/ci.yml), [`deploy.yml`](../.github/workflows/deploy.yml) |
| 3. API | FastAPI, Pydantic, endpoints documentés et testés | [`main.py`](../src/futurisys_api/main.py), [documentation](api.md) |
| 4. PostgreSQL | Script de création, dataset, entrées et sorties tracées, schéma | [`create_db.py`](../scripts/create_db.py), [documentation](base-de-donnees.md) |
| 5. Tests | Unitaires, fonctionnels, cas limites, performances, couverture | [`tests/`](../tests), artefact `coverage` de la CI |
| 6. Documentation | API, modèle, performances, maintenance | [`docs/`](.) |

## Validation avant fusion

La branche `main` est protégée : un commit n'y entre que si les tests ont réussi. Le travail passe par une branche dédiée et une pull request vers `develop`.

## Reste à faire

- Support de présentation pour Aurélien.
- Relecture avec la fiche d'autoévaluation OpenClassrooms.
