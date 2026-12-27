"""Tables PostgreSQL : dataset, entrées du modèle et sorties du modèle."""

from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    Double,
    ForeignKey,
    SmallInteger,
    String,
    func,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, declared_attr, mapped_column, relationship

from futurisys_api.features import ONE_HOT, ORDINAL


class Base(DeclarativeBase):
    pass


def small() -> Mapped[int]:
    return mapped_column(SmallInteger)


def text(size: int) -> Mapped[str]:
    return mapped_column(String(size))


def feature_checks(table: str) -> tuple[CheckConstraint, ...]:
    """Contraintes communes : la base refuse ce que le modèle ne sait pas traiter."""
    checks = [
        CheckConstraint(
            "{} IN ({})".format(column, ", ".join(f"'{value}'" for value in values)),
            name=f"ck_{table}_{column}",
        )
        for column, values in {**ORDINAL, **ONE_HOT}.items()
    ]
    checks.append(CheckConstraint("age BETWEEN 18 AND 70", name=f"ck_{table}_age"))
    checks.append(CheckConstraint("revenu_mensuel > 0", name=f"ck_{table}_revenu_mensuel"))
    return tuple(checks)


class FeatureColumns:
    """Les 25 variables du modèle, communes au dataset et aux entrées."""

    age: Mapped[int] = small()
    revenu_mensuel: Mapped[int]
    nombre_experiences_precedentes: Mapped[int] = small()
    annee_experience_totale: Mapped[int] = small()
    annees_dans_l_entreprise: Mapped[int] = small()
    annees_dans_le_poste_actuel: Mapped[int] = small()
    satisfaction_employee_environnement: Mapped[int] = small()
    note_evaluation_precedente: Mapped[int] = small()
    satisfaction_employee_nature_travail: Mapped[int] = small()
    satisfaction_employee_equipe: Mapped[int] = small()
    satisfaction_employee_equilibre_pro_perso: Mapped[int] = small()
    note_evaluation_actuelle: Mapped[int] = small()
    augementation_salaire_precedente: Mapped[int] = small()
    nombre_participation_pee: Mapped[int] = small()
    nb_formations_suivies: Mapped[int] = small()
    distance_domicile_travail: Mapped[int] = small()
    niveau_education: Mapped[int] = small()
    annees_depuis_la_derniere_promotion: Mapped[int] = small()
    annes_sous_responsable_actuel: Mapped[int] = small()
    genre: Mapped[str] = text(1)
    heure_supplementaires: Mapped[str] = text(3)
    frequence_deplacement: Mapped[str] = text(20)
    statut_marital: Mapped[str] = text(20)
    poste: Mapped[str] = text(50)
    domaine_etude: Mapped[str] = text(50)

    @declared_attr.directive
    def __table_args__(cls) -> tuple[CheckConstraint, ...]:
        return feature_checks(cls.__tablename__)


class Employee(FeatureColumns, Base):
    """Dataset complet, avec la réalité observée."""

    __tablename__ = "employees"

    id_employee: Mapped[int] = mapped_column(primary_key=True, autoincrement=False)
    a_quitte_l_entreprise: Mapped[str] = mapped_column(
        String(3), CheckConstraint("a_quitte_l_entreprise IN ('Non', 'Oui')")
    )


class ModelInput(FeatureColumns, Base):
    """Une demande de prédiction, enregistrée avant l'appel au modèle."""

    __tablename__ = "model_inputs"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    id_employee: Mapped[int | None] = mapped_column(ForeignKey("employees.id_employee"), index=True)
    cree_le: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), index=True
    )
    output: Mapped["ModelOutput | None"] = relationship(back_populates="input")


class ModelOutput(Base):
    """La réponse du modèle à une demande. Une demande sans sortie signale un échec."""

    __tablename__ = "model_outputs"

    input_id: Mapped[UUID] = mapped_column(ForeignKey("model_inputs.id"), primary_key=True)
    version_modele: Mapped[str] = text(20)
    seuil: Mapped[float] = mapped_column(Double)
    probabilite_depart: Mapped[float] = mapped_column(
        Double, CheckConstraint("probabilite_depart BETWEEN 0 AND 1")
    )
    risque_depart: Mapped[bool]
    cree_le: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    input: Mapped[ModelInput] = relationship(back_populates="output")
