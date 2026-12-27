# Conventions

## Branches
- `main` : version stable, taguée (`v1.0.1`…) et protégée. Elle avance jusqu'à `develop` une fois la CI verte.
- `develop` : intégration.
- `feature/<sujet>`, `fix/<sujet>`, `docs/<sujet>`, `ci/<sujet>` : créées depuis `develop`, fusionnées par pull request une fois la CI verte.

## Commits
Format `type: description`, avec `feat`, `fix`, `test`, `docs`, `ci`, `refactor` ou `chore`.

## Code
- `uv run ruff check .` et `uv run ruff format .` avant chaque commit.
- Tout nouvel endpoint a ses tests : cas nominal, cas limite, erreur de validation.
- Couverture d'au moins 90 %, contrôlée par la CI.
- Aucun secret dans le code : `.env` en local, GitHub Secrets dans la CI.

## Expérimentation ML
- Graine aléatoire fixe (42) et découpage stratifié 80/20.
- Le jeu de test ne sert qu'à l'évaluation finale. Réglages et seuil se choisissent en validation croisée.
- Mesures suivies : rappel, précision, F1 et PR-AUC. L'accuracy seule est trompeuse avec 16 % de départs.
- Un modèle livré est produit par `scripts/train_model.py`, jamais depuis un notebook. Il porte une version et ses métadonnées.
- Procédure de mise à jour : [docs/modele.md](docs/modele.md#mise-à-jour).

## Dépendances
Après `uv add <paquet>` :

```bash
uv export --no-hashes --no-emit-project --no-dev -o requirements.txt
uv export --no-hashes --no-emit-project -o requirements-dev.txt
```
