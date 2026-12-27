"""Réentraînement du modèle final retenu dans le notebook TechNova."""

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    average_precision_score,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, OrdinalEncoder, StandardScaler

from futurisys_api.features import FEATURES, NUMERIC, ONE_HOT, ORDINAL, TARGET

RANDOM_STATE = 42
THRESHOLD = 0.5  # maximise le F2 en validation croisée (notebook, section 4.3)


def build_pipeline() -> Pipeline:
    """Prétraitement et modèle réunis : l'API envoie les données brutes telles quelles."""
    encoder = ColumnTransformer(
        [
            ("numeriques", "passthrough", NUMERIC),
            ("ordinales", OrdinalEncoder(categories=list(ORDINAL.values())), list(ORDINAL)),
            (
                "categories",
                OneHotEncoder(categories=list(ONE_HOT.values()), sparse_output=False),
                list(ONE_HOT),
            ),
        ]
    )
    model = LogisticRegression(
        C=0.01, class_weight="balanced", max_iter=1000, random_state=RANDOM_STATE
    )
    return Pipeline([("encodage", encoder), ("echelle", StandardScaler()), ("modele", model)])


def split(dataset: pd.DataFrame) -> list:
    """Même découpage que le notebook : 80 % entraînement, 20 % test, stratifié."""
    target = dataset[TARGET].eq("Oui").astype(int)
    return train_test_split(
        dataset[FEATURES], target, test_size=0.2, stratify=target, random_state=RANDOM_STATE
    )


def evaluate(pipeline: Pipeline, features: pd.DataFrame, target: pd.Series) -> dict[str, float]:
    probabilities = pipeline.predict_proba(features)[:, 1]
    predicted = probabilities >= THRESHOLD
    return {
        "accuracy": round(accuracy_score(target, predicted), 4),
        "precision": round(precision_score(target, predicted), 4),
        "rappel": round(recall_score(target, predicted), 4),
        "f1": round(f1_score(target, predicted), 4),
        "pr_auc": round(average_precision_score(target, probabilities), 4),
    }
