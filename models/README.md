# Modèle

Déposer ici le pipeline entraîné, sous le nom `model.joblib` (ou adapter `MODEL_PATH` dans `.env`).
Le contenu de ce dossier est ignoré par Git (sauf ce fichier).

- Exporter le **pipeline complet** (prétraitement + modèle), pas seulement l'estimateur.
- Noter les versions de Python et de scikit-learn de l'entraînement : elles doivent
  correspondre à celles de ce projet pour que le fichier se recharge de façon fiable.
- scikit-learn est figé en 1.7.2 : la 1.10.0 est bloquée par Smart App Control sur le PC de
  développement (1.5.2 et 1.6.1 y fonctionnent aussi). À aligner sur la version d'entraînement.
- Ne charger que des fichiers `.joblib` de confiance : leur chargement peut exécuter du code.
