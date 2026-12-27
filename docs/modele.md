# Modèle d'attrition

Estime la probabilité qu'un employé quitte l'entreprise. Il vient du projet 4 (TechNova Partners), où le notebook compare plusieurs modèles et justifie ce choix.

## Fiche

| | |
|---|---|
| Algorithme | Régression logistique, classes équilibrées, C = 0,01 |
| Données | 1 470 employés, dont 237 départs (16 %) |
| Entraînement et test | 1 176 et 294 employés, découpage stratifié |
| Entrée | 25 variables brutes ; l'encodage et la mise à l'échelle font partie du modèle |
| Seuil de décision | 0,50, choisi en validation croisée pour favoriser le rappel (F2) |
| Fichiers | `models/model.joblib` et ses métadonnées `models/model.json` |

## Performances sur le jeu de test

| Mesure | Valeur | Lecture |
|---|---|---|
| Rappel | 0,74 | 3 départs sur 4 sont détectés |
| Précision | 0,43 | Plus d'une alerte sur deux est une fausse alerte |
| F1 | 0,54 | |
| Accuracy | 0,80 | Prédire « reste » pour tout le monde donnerait 0,84 : cette mesure est peu utile ici |
| PR-AUC | 0,56 | Le hasard donnerait 0,16 |

Le notebook ne contenait pas de modèle exporté. Il a été réentraîné avec les mêmes données, le même découpage et les mêmes réglages. Les tests vérifient que les scores sont ceux du notebook.

Principaux facteurs selon SHAP : heures supplémentaires, satisfaction liée à l'environnement et au travail, évaluation précédente, nombre d'expériences précédentes.

## Limites

- **Aide à la discussion, pas à la décision.** Vu la précision, une alerte ne prouve rien sur une personne.
- Le modèle utilise le genre, l'âge et le statut marital. Un usage réel demanderait une analyse des biais et une étude de conformité (RGPD, règlement européen sur l'IA).
- Les scores mesurés sur le dataset complet (`query_db.py resume`) sont optimistes : 80 % de ces employés ont servi à l'entraînement.
- L'API accepte des valeurs plausibles mais absentes de l'entraînement, comme un âge de 61 à 70 ans. Les prédictions y sont moins fiables.

## Mise à jour

À faire tous les 6 mois, ou plus tôt si le rappel mesuré sur les départs réels passe sous 0,65.

1. Déposer les nouveaux extraits dans `data/raw/`.
2. Créer une branche `feature/modele-x.y.z`.
3. Lancer `python scripts/train_model.py --version x.y.z`.
4. Comparer `metriques_test` dans `models/model.json` avec la version précédente. Ne pas livrer une version moins bonne.
5. Adapter les valeurs attendues dans `tests/`, ouvrir une pull request, fusionner, puis poser un tag.

Pour revenir en arrière, redéployer le tag précédent. Chaque prédiction garde la version du modèle qui l'a produite.

Un modèle ne se recharge de façon fiable qu'avec la version de scikit-learn qui l'a créé : l'API refuse de démarrer si elles diffèrent.
