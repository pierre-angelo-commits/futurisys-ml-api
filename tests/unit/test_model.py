"""Le modèle livré doit reproduire les résultats du notebook TechNova."""

import json
import shutil
from pathlib import Path

import pytest

from futurisys_api.dataset import load_dataset
from futurisys_api.features import FEATURES, TARGET
from futurisys_api.prediction import load_model
from futurisys_api.training import build_pipeline, evaluate, split

MODEL_PATH = Path("models/model.joblib")


@pytest.fixture(scope="module")
def dataset():
    return load_dataset()


@pytest.fixture(scope="module")
def model():
    return load_model(MODEL_PATH)


def test_dataset_is_complete(dataset):
    assert len(dataset) == 1470
    assert dataset["id_employee"].is_unique
    assert not dataset.isna().any().any()
    assert (dataset[TARGET] == "Oui").sum() == 237


def test_performance_matches_notebook(dataset, model):
    _, x_test, _, y_test = split(dataset)
    scores = evaluate(model.pipeline, x_test, y_test)
    assert scores["accuracy"] == pytest.approx(0.80, abs=0.005)
    assert scores["precision"] == pytest.approx(0.43, abs=0.005)
    assert scores["rappel"] == pytest.approx(0.74, abs=0.005)
    assert scores["f1"] == pytest.approx(0.54, abs=0.005)
    assert scores == model.metadata["metriques_test"]


def test_extreme_probabilities_match_notebook(dataset, model):
    _, x_test, _, y_test = split(dataset)
    probabilities = model.pipeline.predict_proba(x_test)[:, 1]
    assert probabilities[y_test == 1].max() == pytest.approx(0.96, abs=0.005)
    assert probabilities.min() == pytest.approx(0.04, abs=0.005)


def test_training_is_reproducible(dataset, model):
    x_train, x_test, y_train, _ = split(dataset)
    retrained = build_pipeline().fit(x_train, y_train)
    assert retrained.predict_proba(x_test) == pytest.approx(model.pipeline.predict_proba(x_test))


def test_single_prediction_matches_batch(dataset, model):
    row = dataset.iloc[0]
    probability, at_risk = model.predict(row.to_dict())
    batch = model.pipeline.predict_proba(dataset[FEATURES].head(1))[0, 1]
    assert probability == pytest.approx(batch)
    assert at_risk is (probability >= 0.5)


def test_overtime_increases_risk(dataset, model):
    row = dataset.iloc[0].to_dict()
    with_overtime, _ = model.predict(row | {"heure_supplementaires": "Oui"})
    without_overtime, _ = model.predict(row | {"heure_supplementaires": "Non"})
    assert with_overtime > without_overtime


def test_unknown_category_is_rejected(dataset, model):
    with pytest.raises(ValueError):
        model.predict(dataset.iloc[0].to_dict() | {"poste": "Astronaute"})


def test_model_from_other_sklearn_version_is_rejected(tmp_path):
    shutil.copy(MODEL_PATH, tmp_path / "model.joblib")
    metadata = json.loads(MODEL_PATH.with_suffix(".json").read_text(encoding="utf-8"))
    metadata["scikit_learn"] = "0.0.1"
    (tmp_path / "model.json").write_text(json.dumps(metadata), encoding="utf-8")
    with pytest.raises(RuntimeError, match="0.0.1"):
        load_model(tmp_path / "model.joblib")


def test_extracts_with_missing_employee_are_rejected(tmp_path):
    for file in Path("data/raw").glob("*.csv"):
        shutil.copy(file, tmp_path)
    survey = tmp_path / "extrait_sondage.csv"
    lines = survey.read_text(encoding="utf-8").splitlines()
    survey.write_text("\n".join(lines[:-1]), encoding="utf-8")
    with pytest.raises(ValueError, match="mêmes employés"):
        load_dataset(tmp_path)
