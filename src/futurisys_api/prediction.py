"""Chargement du modèle et calcul d'une prédiction."""

import json
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import joblib
import pandas as pd
import sklearn
from sklearn.pipeline import Pipeline

from futurisys_api.features import FEATURES


@dataclass(frozen=True)
class Model:
    pipeline: Pipeline
    metadata: dict[str, Any]

    @property
    def version(self) -> str:
        return self.metadata["version"]

    @property
    def threshold(self) -> float:
        return self.metadata["seuil"]

    def predict(self, features: Mapping[str, Any]) -> tuple[float, bool]:
        """Renvoie la probabilité de départ et la décision au seuil retenu."""
        row = pd.DataFrame([{name: features[name] for name in FEATURES}])
        probability = float(self.pipeline.predict_proba(row)[0, 1])
        return probability, probability >= self.threshold


def load_model(path: Path) -> Model:
    metadata = json.loads(path.with_suffix(".json").read_text(encoding="utf-8"))
    if metadata["scikit_learn"] != sklearn.__version__:
        raise RuntimeError(
            f"Modèle entraîné avec scikit-learn {metadata['scikit_learn']}, "
            f"version installée : {sklearn.__version__}. Relancer scripts/train_model.py."
        )
    return Model(pipeline=joblib.load(path), metadata=metadata)
