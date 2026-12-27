import pytest
from sqlalchemy import create_engine, func, select, text
from sqlalchemy.exc import DBAPIError

from futurisys_api.bootstrap import bootstrap
from futurisys_api.tables import Employee


def test_dataset_is_inserted(app_engine):
    with app_engine.connect() as connection:
        assert connection.scalar(select(func.count()).select_from(Employee)) == 1470
        left = select(func.count()).where(Employee.a_quitte_l_entreprise == "Oui")
        assert connection.scalar(left) == 237


def test_bootstrap_can_be_run_again(database_urls):
    assert bootstrap(*database_urls) == 0


def test_app_and_admin_accounts_must_differ(database_urls):
    admin, _ = database_urls
    with pytest.raises(ValueError, match="autre compte"):
        bootstrap(admin, admin)


@pytest.mark.parametrize(
    "statement",
    [
        "DELETE FROM employees",
        "UPDATE employees SET age = 30",
        "DELETE FROM model_inputs",
        "UPDATE model_outputs SET risque_depart = true",
        "DROP TABLE model_outputs",
        "CREATE TABLE intrus (id int)",
    ],
)
def test_app_account_cannot_alter_history(app_engine, statement):
    refusal = "permission denied|must be owner"
    with app_engine.connect() as connection, pytest.raises(DBAPIError, match=refusal):
        connection.execute(text(statement))


def test_database_refuses_unknown_category(database_urls):
    engine = create_engine(database_urls[0])
    with engine.connect() as connection, pytest.raises(DBAPIError, match="ck_employees_poste"):
        connection.execute(text("UPDATE employees SET poste = 'Astronaute'"))
    engine.dispose()
