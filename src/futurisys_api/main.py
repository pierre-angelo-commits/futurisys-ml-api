"""Point d'entrée de l'API."""

import logging
import secrets
from collections.abc import AsyncIterator, Iterator
from contextlib import asynccontextmanager
from typing import Annotated
from uuid import UUID

from fastapi import Depends, FastAPI, HTTPException, Query, Request, Security, status
from fastapi.responses import JSONResponse
from fastapi.security import APIKeyHeader
from sqlalchemy.exc import DBAPIError
from sqlalchemy.orm import Session

from futurisys_api import __version__, service
from futurisys_api.config import get_settings
from futurisys_api.database import is_reachable, make_engine
from futurisys_api.prediction import Model, load_model
from futurisys_api.schemas import (
    EmployeeFeatures,
    Health,
    ModelInfo,
    Prediction,
    PredictionDetail,
)

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Au démarrage : configuration, modèle et base. Une erreur empêche l'API de démarrer."""
    settings = get_settings()
    app.state.settings = settings
    app.state.model = load_model(settings.model_path)
    app.state.engine = make_engine(settings.database_url.get_secret_value())
    yield
    app.state.engine.dispose()


app = FastAPI(
    title="Futurisys ML API",
    version=__version__,
    description="Estime le risque de départ d'un employé et trace chaque échange en base.",
    lifespan=lifespan,
)


@app.exception_handler(DBAPIError)
def database_error(request: Request, error: DBAPIError) -> JSONResponse:
    # Le détail reste dans les journaux : il peut contenir des données d'employés.
    logger.error("Erreur PostgreSQL sur %s : %s", request.url.path, type(error.orig).__name__)
    return JSONResponse(
        {"detail": "Base de données indisponible"}, status.HTTP_503_SERVICE_UNAVAILABLE
    )


def get_session(request: Request) -> Iterator[Session]:
    with Session(request.app.state.engine) as session:
        yield session


def get_model(request: Request) -> Model:
    return request.app.state.model


def check_api_key(
    request: Request,
    key: Annotated[str | None, Security(APIKeyHeader(name="X-API-Key", auto_error=False))],
) -> None:
    expected = request.app.state.settings.api_key.get_secret_value()
    if key is None or not secrets.compare_digest(key.encode(), expected.encode()):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Clé d'API absente ou invalide")


DbSession = Annotated[Session, Depends(get_session)]
LoadedModel = Annotated[Model, Depends(get_model)]
PROTECTED = {
    "dependencies": [Depends(check_api_key)],
    "responses": {
        401: {"description": "Clé d'API absente ou invalide"},
        503: {"description": "Base de données indisponible"},
    },
}


@app.get("/health", tags=["supervision"])
def health(request: Request, model: LoadedModel) -> Health:
    """État de l'API, du modèle et de la base. Accessible sans clé."""
    reachable = is_reachable(request.app.state.engine)
    return Health(
        status="ok" if reachable else "degraded",
        environment=request.app.state.settings.environment,
        model_version=model.version,
        database_reachable=reachable,
    )


@app.get("/model", tags=["modèle"], **PROTECTED)
def model_info(model: LoadedModel) -> ModelInfo:
    """Version, seuil et performances du modèle."""
    return ModelInfo(**model.metadata)


@app.post("/predictions", tags=["prédictions"], status_code=201, **PROTECTED)
def create_prediction(
    employee: EmployeeFeatures, session: DbSession, model: LoadedModel
) -> Prediction:
    """Prédit le risque de départ à partir des informations fournies."""
    return service.predict(session, model, employee.model_dump())


@app.post(
    "/employees/{id_employee}/predictions", tags=["prédictions"], status_code=201, **PROTECTED
)
def create_employee_prediction(
    id_employee: int, session: DbSession, model: LoadedModel
) -> Prediction:
    """Prédit le risque de départ d'un employé du dataset."""
    prediction = service.predict_employee(session, model, id_employee)
    if prediction is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Employé inconnu")
    return prediction


@app.get("/predictions", tags=["historique"], **PROTECTED)
def list_predictions(
    session: DbSession, limit: Annotated[int, Query(ge=1, le=100)] = 20
) -> list[Prediction]:
    """Dernières prédictions, de la plus récente à la plus ancienne."""
    return service.list_predictions(session, limit)


@app.get("/predictions/{prediction_id}", tags=["historique"], **PROTECTED)
def get_prediction(prediction_id: UUID, session: DbSession) -> PredictionDetail:
    """Une prédiction passée, avec les données envoyées au modèle."""
    prediction = service.get_prediction(session, prediction_id)
    if prediction is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Prédiction inconnue")
    return prediction
