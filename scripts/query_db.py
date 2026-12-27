"""Interroge la base et le modèle.

Usage :
  python scripts/query_db.py resume              statistiques des prédictions enregistrées
  python scripts/query_db.py predire 1 2 4       prédit des employés du dataset via l'API
  python scripts/query_db.py exporter fichier    exporte entrées et sorties en CSV
"""

import argparse
import json
import urllib.error
import urllib.request
from pathlib import Path

import pandas as pd
from sqlalchemy import select, text

from futurisys_api.config import get_settings
from futurisys_api.database import make_engine
from futurisys_api.features import FEATURES
from futurisys_api.tables import ModelInput, ModelOutput

SUMMARY = """
SELECT o.version_modele,
       count(*) AS predictions,
       count(*) FILTER (WHERE o.risque_depart) AS a_risque,
       round(avg(o.probabilite_depart)::numeric, 3) AS probabilite_moyenne,
       count(e.id_employee) AS employes_connus,
       count(*) FILTER (WHERE o.risque_depart = (e.a_quitte_l_entreprise = 'Oui')) AS correctes
FROM model_outputs o
JOIN model_inputs i ON i.id = o.input_id
LEFT JOIN employees e USING (id_employee)
GROUP BY o.version_modele
ORDER BY o.version_modele
"""


def predict(url: str, api_key: str, id_employee: int) -> None:
    request = urllib.request.Request(
        f"{url}/employees/{id_employee}/predictions",
        method="POST",
        headers={"X-API-Key": api_key},
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            result = json.load(response)
    except urllib.error.HTTPError as error:
        print(f"Employé {id_employee} : erreur {error.code}, {error.read().decode()}")
        return
    label = "à risque" if result["risque_depart"] else "stable"
    print(f"Employé {id_employee} : {result['probabilite_depart']:.1%} ({label}), {result['id']}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("resume")
    predict_parser = commands.add_parser("predire")
    predict_parser.add_argument("ids", nargs="+", type=int)
    predict_parser.add_argument("--url", default="http://127.0.0.1:8000")
    commands.add_parser("exporter").add_argument("fichier", type=Path)
    args = parser.parse_args()

    settings = get_settings()
    if args.command == "predire":
        for id_employee in args.ids:
            predict(args.url, settings.api_key.get_secret_value(), id_employee)
        return

    engine = make_engine(settings.database_url.get_secret_value())
    if args.command == "resume":
        print(pd.read_sql(text(SUMMARY), engine).to_string(index=False))
        return

    columns = [
        ModelInput.id,
        ModelInput.id_employee,
        ModelInput.cree_le,
        *(getattr(ModelInput, name) for name in FEATURES),
        ModelOutput.version_modele,
        ModelOutput.seuil,
        ModelOutput.probabilite_depart,
        ModelOutput.risque_depart,
    ]
    rows = pd.read_sql(
        select(*columns).join(ModelInput.output).order_by(ModelInput.cree_le), engine
    )
    args.fichier.parent.mkdir(parents=True, exist_ok=True)
    rows.to_csv(args.fichier, index=False, lineterminator="\n")
    print(f"{len(rows)} échanges exportés dans {args.fichier}")


if __name__ == "__main__":
    main()
