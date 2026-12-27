"""Schémas d'entrée et de sortie de l'API, validés par Pydantic."""

from datetime import datetime
from typing import Annotated, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator

Score = Annotated[int, Field(ge=1, le=4)]
Years = Annotated[int, Field(ge=0, le=50)]

EXAMPLE = {
    "age": 41,
    "revenu_mensuel": 5993,
    "nombre_experiences_precedentes": 8,
    "annee_experience_totale": 8,
    "annees_dans_l_entreprise": 6,
    "annees_dans_le_poste_actuel": 4,
    "satisfaction_employee_environnement": 2,
    "note_evaluation_precedente": 3,
    "satisfaction_employee_nature_travail": 4,
    "satisfaction_employee_equipe": 1,
    "satisfaction_employee_equilibre_pro_perso": 1,
    "note_evaluation_actuelle": 3,
    "augementation_salaire_precedente": 11,
    "nombre_participation_pee": 0,
    "nb_formations_suivies": 0,
    "distance_domicile_travail": 1,
    "niveau_education": 2,
    "annees_depuis_la_derniere_promotion": 0,
    "annes_sous_responsable_actuel": 5,
    "genre": "F",
    "heure_supplementaires": "Oui",
    "frequence_deplacement": "Occasionnel",
    "statut_marital": "Célibataire",
    "poste": "Cadre Commercial",
    "domaine_etude": "Infra & Cloud",
}


class EmployeeFeatures(BaseModel):
    """Situation d'un employé. Les noms des champs sont ceux des extraits RH d'origine."""

    model_config = ConfigDict(
        extra="forbid",
        strict=True,
        from_attributes=True,
        json_schema_extra={"examples": [EXAMPLE]},
    )

    age: int = Field(ge=18, le=70)
    revenu_mensuel: int = Field(gt=0, le=100_000, description="Revenu mensuel en euros")
    nombre_experiences_precedentes: int = Field(ge=0, le=30)
    annee_experience_totale: Years
    annees_dans_l_entreprise: Years
    annees_dans_le_poste_actuel: Years
    satisfaction_employee_environnement: Score
    note_evaluation_precedente: Score
    satisfaction_employee_nature_travail: Score
    satisfaction_employee_equipe: Score
    satisfaction_employee_equilibre_pro_perso: Score
    note_evaluation_actuelle: Score
    augementation_salaire_precedente: int = Field(
        ge=0, le=100, description="Dernière augmentation, en %"
    )
    nombre_participation_pee: int = Field(ge=0, le=3)
    nb_formations_suivies: int = Field(ge=0, le=20)
    distance_domicile_travail: int = Field(ge=0, le=200, description="Distance en km")
    niveau_education: int = Field(ge=1, le=5)
    annees_depuis_la_derniere_promotion: Years
    annes_sous_responsable_actuel: Years
    genre: Literal["F", "M"]
    heure_supplementaires: Literal["Non", "Oui"]
    frequence_deplacement: Literal["Aucun", "Occasionnel", "Frequent"]
    statut_marital: Literal["Célibataire", "Divorcé(e)", "Marié(e)"]
    poste: Literal[
        "Assistant de Direction",
        "Cadre Commercial",
        "Consultant",
        "Directeur Technique",
        "Manager",
        "Représentant Commercial",
        "Ressources Humaines",
        "Senior Manager",
        "Tech Lead",
    ]
    domaine_etude: Literal[
        "Autre",
        "Entrepreunariat",
        "Infra & Cloud",
        "Marketing",
        "Ressources Humaines",
        "Transformation Digitale",
    ]

    @model_validator(mode="after")
    def check_consistency(self) -> "EmployeeFeatures":
        if self.annees_dans_l_entreprise > self.annee_experience_totale:
            raise ValueError("annees_dans_l_entreprise dépasse annee_experience_totale")
        for name in (
            "annees_dans_le_poste_actuel",
            "annees_depuis_la_derniere_promotion",
            "annes_sous_responsable_actuel",
        ):
            if getattr(self, name) > self.annees_dans_l_entreprise:
                raise ValueError(f"{name} dépasse annees_dans_l_entreprise")
        return self


class Prediction(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID = Field(description="Identifiant de la demande, pour la retrouver plus tard")
    id_employee: int | None = Field(description="Employé du dataset, si la demande en vient")
    cree_le: datetime
    probabilite_depart: float = Field(ge=0, le=1)
    risque_depart: bool = Field(description="Vrai si la probabilité atteint le seuil")
    seuil: float
    version_modele: str


class PredictionDetail(Prediction):
    entree: EmployeeFeatures


class ModelInfo(BaseModel):
    nom: str
    version: str
    algorithme: str
    seuil: float
    entraine_le: str
    scikit_learn: str
    lignes_entrainement: int
    lignes_test: int
    metriques_test: dict[str, float]


class Health(BaseModel):
    status: Literal["ok", "degraded"]
    environment: str
    model_version: str
    database_reachable: bool
