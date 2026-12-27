"""Chargement du dataset : jointure et nettoyage des trois extraits RH."""

from pathlib import Path

import pandas as pd

from futurisys_api.features import FEATURES, TARGET


def load_dataset(directory: Path = Path("data/raw")) -> pd.DataFrame:
    """Renvoie une ligne par employé : identifiant, variables du modèle et cible."""
    sirh = pd.read_csv(directory / "extrait_sirh.csv")
    evaluations = pd.read_csv(directory / "extrait_eval.csv")
    survey = pd.read_csv(directory / "extrait_sondage.csv")

    evaluations["id_employee"] = evaluations["eval_number"].str.removeprefix("E_").astype(int)
    survey["id_employee"] = survey["code_sondage"].astype(int)
    evaluations["augementation_salaire_precedente"] = (
        evaluations["augementation_salaire_precedente"].str.rstrip(" %").astype(int)
    )

    merged = sirh.merge(evaluations, on="id_employee", validate="one_to_one").merge(
        survey, on="id_employee", validate="one_to_one"
    )
    if not len(merged) == len(sirh) == len(evaluations) == len(survey):
        raise ValueError("Les trois extraits ne décrivent pas les mêmes employés")
    return merged[["id_employee", *FEATURES, TARGET]]
