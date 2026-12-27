"""Réentraîne le modèle, l'évalue sur le jeu de test et l'enregistre dans models/.

Usage : python scripts/train_model.py --version 1.0.0
"""

import argparse
import json
from datetime import date
from pathlib import Path

import joblib
import sklearn

from futurisys_api.dataset import load_dataset
from futurisys_api.training import THRESHOLD, build_pipeline, evaluate, split


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", required=True, help="version du modèle, ex. 1.0.0")
    parser.add_argument("--output", type=Path, default=Path("models/model.joblib"))
    args = parser.parse_args()

    x_train, x_test, y_train, y_test = split(load_dataset())
    pipeline = build_pipeline().fit(x_train, y_train)
    metadata = {
        "nom": "attrition-technova",
        "version": args.version,
        "algorithme": "Régression logistique équilibrée (C=0.01)",
        "seuil": THRESHOLD,
        "entraine_le": date.today().isoformat(),
        "scikit_learn": sklearn.__version__,
        "lignes_entrainement": len(x_train),
        "lignes_test": len(x_test),
        "metriques_test": evaluate(pipeline, x_test, y_test),
    }
    joblib.dump(pipeline, args.output)
    text = json.dumps(metadata, ensure_ascii=False, indent=2) + "\n"
    args.output.with_suffix(".json").write_text(text, encoding="utf-8", newline="\n")
    print(text)


if __name__ == "__main__":
    main()
