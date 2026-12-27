from typing import get_args

import pytest
from pydantic import ValidationError

from futurisys_api.dataset import load_dataset
from futurisys_api.features import FEATURES, ONE_HOT, ORDINAL
from futurisys_api.schemas import EmployeeFeatures
from futurisys_api.tables import FeatureColumns


def test_schema_table_and_model_share_the_same_features():
    assert set(EmployeeFeatures.model_fields) == set(FEATURES)
    assert set(FeatureColumns.__annotations__) == set(FEATURES)


@pytest.mark.parametrize(("name", "values"), {**ORDINAL, **ONE_HOT}.items())
def test_schema_accepts_exactly_the_model_categories(name, values):
    assert list(get_args(EmployeeFeatures.model_fields[name].annotation)) == values


def test_every_employee_of_the_dataset_is_valid():
    for row in load_dataset()[FEATURES].to_dict("records"):
        EmployeeFeatures.model_validate(row)


@pytest.mark.parametrize(
    "change",
    [
        {"age": 17},
        {"age": 71},
        {"age": "41"},
        {"age": 41.5},
        {"age": None},
        {"revenu_mensuel": 0},
        {"satisfaction_employee_equipe": 0},
        {"satisfaction_employee_equipe": 5},
        {"distance_domicile_travail": -1},
        {"poste": "Astronaute"},
        {"genre": "f"},
        {"champ_inconnu": 1},
        {"annees_dans_l_entreprise": 9},
        {"annees_dans_le_poste_actuel": 7},
        {"annees_depuis_la_derniere_promotion": 7},
        {"annes_sous_responsable_actuel": 7},
    ],
    ids=str,
)
def test_invalid_values_are_rejected(employee, change):
    with pytest.raises(ValidationError):
        EmployeeFeatures.model_validate(employee | change)


def test_boundaries_are_accepted(employee):
    EmployeeFeatures.model_validate(employee | {"age": 18})
    EmployeeFeatures.model_validate(employee | {"age": 70})


@pytest.mark.parametrize("name", FEATURES)
def test_every_field_is_required(employee, name):
    del employee[name]
    with pytest.raises(ValidationError):
        EmployeeFeatures.model_validate(employee)
