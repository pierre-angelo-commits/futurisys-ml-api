# Conventions

## Branches
- `main` : version stable, taguée (`v0.1.0`, `v1.0.0`…).
- `develop` : intégration.
- `feature/<sujet>`, `fix/<sujet>`, `docs/<sujet>` : créées depuis `develop`, fusionnées par pull request une fois la CI verte.

## Commits
Format `type: description`, avec `feat`, `fix`, `test`, `docs`, `ci`, `refactor` ou `chore`.

## Code
- `uv run ruff check .` et `uv run ruff format .` avant chaque commit.
- Tout nouvel endpoint a ses tests : cas nominal, cas limite, erreur de validation.
- Aucun secret dans le code : `.env` en local, GitHub Secrets dans la CI.

## Dépendances
Après `uv add <paquet>` : `uv export --no-hashes --no-emit-project -o requirements.txt`.
