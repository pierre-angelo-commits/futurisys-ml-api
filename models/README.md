# Modèle

- `model.joblib` : prétraitement et régression logistique, en un seul objet scikit-learn.
- `model.json` : version, seuil, performances et version de scikit-learn.

Les deux sont produits par `scripts/train_model.py`. Ne charger que des fichiers `.joblib` de confiance : leur chargement peut exécuter du code.
