"""Point d'entrée de l'API."""

from typing import Annotated

from fastapi import Depends, FastAPI
from pydantic import BaseModel

from futurisys_api.config import Settings, get_settings
from futurisys_api.database import is_reachable, make_engine

app = FastAPI(title="Futurisys ML API", version="0.1.0")


class Health(BaseModel):
    status: str
    environment: str
    model_present: bool
    database_reachable: bool


@app.get("/health", tags=["supervision"])
def health(settings: Annotated[Settings, Depends(get_settings)]) -> Health:
    """Indique si l'API tourne, et si le modèle et la base sont branchés."""
    database_reachable = False
    if settings.database_url:
        engine = make_engine(settings.database_url.get_secret_value(), timeout=3)
        database_reachable = is_reachable(engine)
        engine.dispose()
    return Health(
        status="ok",
        environment=settings.environment,
        model_present=settings.model_path.is_file(),
        database_reachable=database_reachable,
    )
