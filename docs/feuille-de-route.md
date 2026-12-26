# Feuille de route

Synthèse de l'énoncé OpenClassrooms : déployer le modèle du projet 3 (consommation de
bâtiments) ou du projet 4 (classification). Un déploiement local de l'API est accepté
(mise à jour de l'énoncé du 10/09/2026).

| Étape | Attendu | État |
|---|---|---|
| 1. Git | Structure, commits clairs, branches, tags, README | Socle posé |
| 2. CI/CD | Tests à chaque push, validation avant fusion, environnements, secrets, déploiement ; moins de 10 min | Tests automatisés ; reste le déploiement et la protection de `main` (dépôt public ou GitHub Pro requis) |
| 3. API | FastAPI, Pydantic, endpoints documentés et testés | `/health` seul ; attend le modèle |
| 4. PostgreSQL | `create_db.py`, dataset inséré, inputs et outputs enregistrés, schéma UML | Connexion prête ; attend le dataset |
| 5. Tests | Unitaires et fonctionnels, cas limites, performances du modèle, couverture | Outillage prêt |
| 6. Documentation | API, modèle, performances, maintenance, protocole de mise à jour | À faire |

Livrables complémentaires : authentification et sécurisation de l'API, exemples d'entrées
en base (SQL ou CSV), scripts d'interrogation, support de présentation pour Aurélien.

## À rapporter de l'autre PC

1. Le dataset, brut et nettoyé.
2. Le notebook d'entraînement.
3. Le pipeline entraîné en `.joblib`, s'il existe.
4. Les versions de Python et des bibliothèques (`pip freeze`).
