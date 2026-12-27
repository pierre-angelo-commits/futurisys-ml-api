"""Prédiction tracée : entrée en base, lecture, calcul, puis sortie en base."""

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from futurisys_api.features import FEATURES
from futurisys_api.prediction import Model
from futurisys_api.schemas import EmployeeFeatures, Prediction, PredictionDetail
from futurisys_api.tables import Employee, ModelInput, ModelOutput


def _features(row: Employee | ModelInput) -> dict:
    return {name: getattr(row, name) for name in FEATURES}


def _to_schema(entry: ModelInput, output: ModelOutput) -> Prediction:
    return Prediction(
        id=entry.id,
        id_employee=entry.id_employee,
        cree_le=entry.cree_le,
        probabilite_depart=output.probabilite_depart,
        risque_depart=output.risque_depart,
        seuil=output.seuil,
        version_modele=output.version_modele,
    )


def predict(
    session: Session, model: Model, features: dict, id_employee: int | None = None
) -> Prediction:
    entry = ModelInput(id_employee=id_employee, **features)
    session.add(entry)
    # Validé tout de suite : si le modèle échoue, la demande reste tracée.
    session.commit()

    # Après le commit, les valeurs sont relues en base : le modèle ne voit que ce qui est stocké.
    probability, at_risk = model.predict(_features(entry))
    output = ModelOutput(
        input_id=entry.id,
        version_modele=model.version,
        seuil=model.threshold,
        probabilite_depart=probability,
        risque_depart=at_risk,
    )
    session.add(output)
    session.commit()
    return _to_schema(entry, output)


def predict_employee(session: Session, model: Model, id_employee: int) -> Prediction | None:
    employee = session.get(Employee, id_employee)
    if employee is None:
        return None
    return predict(session, model, _features(employee), id_employee)


def get_prediction(session: Session, prediction_id: UUID) -> PredictionDetail | None:
    entry = session.get(ModelInput, prediction_id)
    if entry is None or entry.output is None:
        return None
    return PredictionDetail(
        **_to_schema(entry, entry.output).model_dump(),
        entree=EmployeeFeatures.model_validate(entry),
    )


def list_predictions(session: Session, limit: int) -> list[Prediction]:
    query = (
        select(ModelInput)
        .join(ModelInput.output)
        .options(joinedload(ModelInput.output))
        .order_by(ModelInput.cree_le.desc())
        .limit(limit)
    )
    return [_to_schema(entry, entry.output) for entry in session.scalars(query)]
