# Feuille de route

Synthèse de l'énoncé OpenClassrooms : déployer le modèle du projet 3 (consommation de
bâtiments) ou du projet 4 (classification). Un déploiement local de l'API est accepté
(mise à jour de l'énoncé du 10/09/2026).

| Étape | Attendu | État |
|---|---|---|
| 1. Git | Structure, commits clairs, branches, tags, README | En place : dépôt, branches `main` et `develop`, conventions, README. Reste le premier tag |
| 2. CI/CD | Tests à chaque push, validation avant fusion, environnements, secrets, déploiement ; moins de 10 min | Lint et tests avec PostgreSQL à chaque push et pull request (environ 1 min) ; reste le déploiement et la protection de `main` (dépôt public ou GitHub Pro requis) |
| 3. API | FastAPI, Pydantic, endpoints documentés et testés | `/health` seul ; attend le modèle |
| 4. PostgreSQL | `create_db.py`, dataset inséré, inputs et outputs enregistrés, schéma UML | Connexion testée dans la CI ; reste l'installation locale, puis les tables (attend le dataset) |
| 5. Tests | Unitaires et fonctionnels, cas limites, performances du modèle, couverture | 6 tests sur le socle, couverture mesurée ; reste les tests du modèle et de la prédiction |
| 6. Documentation | API, modèle, performances, maintenance, protocole de mise à jour | À faire |

Livrables complémentaires : authentification et sécurisation de l'API, exemples d'entrées
en base (SQL ou CSV), scripts d'interrogation, support de présentation pour Aurélien.

## Décisions et contraintes

- **Modèle à déployer** : projet 3 ou projet 4, à trancher.
- **Smart App Control** est actif sur le PC de développement et bloque certains binaires :
  - lancer les outils avec `python -m` (`pytest.exe` est bloqué) ;
  - connecteur PostgreSQL `pg8000`, en Python pur (la DLL de `psycopg` est bloquée) ;
  - scikit-learn figé en 1.7.2 (la 1.10.0 est bloquée ; 1.5.2 et 1.6.1 fonctionnent aussi).
- **PostgreSQL local** : pas encore installé. La CI utilise la version 17.
- **Protection de `main`** : indisponible sur un dépôt privé gratuit.

## À rapporter de l'autre PC

1. Le dataset, brut et nettoyé, à déposer dans `data/`.
2. Le notebook d'entraînement.
3. Le pipeline entraîné complet, prétraitement inclus, à déposer dans `models/model.joblib`.
4. Les versions de Python et des bibliothèques (`pip freeze`), surtout celle de scikit-learn :
   si elle diffère de 1.7.2, il faudra l'aligner ou réentraîner le modèle.
