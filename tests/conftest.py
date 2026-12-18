# tests/conftest.py
import os
import random
import shutil
import tempfile
from typing import Any, Dict

from faker import Faker
from fastapi import BackgroundTasks
from fastapi.testclient import TestClient
from pytest import fixture
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from sqlalchemy.sql import text

os.environ["CONFIG_PATH"] = "config"
os.environ["ENV_FILE"] = ".env.test"

from ei.cmpe.cmpe_api.config import (
    get_artifactory_settings,
    get_astro_settings,
    get_database_settings,
    get_rhbk_settings,
    get_rhsso_settings,
    get_settings,
    get_terraform_settings,
    get_vault_settings,
)
from ei.cmpe.cmpe_api.dependencies import get_db
from ei.cmpe.cmpe_api.dependencies.security import admin_authorization, user_authorization
from ei.cmpe.cmpe_api.orm.models import Base
from ei.cmpe.cmpe_api.schemas import User
from ei.cmpe.cmpe_api.security import SecurityLevel
from ei.cmpe.cmpe_api.app import app

from ei.cmpe.cmpe_api.lib.astro.user import AstroTeamUser, AstroUser


def _mock_user_with_teams(
    mocker, make_persoid, team_codes: list[str], official_team: str, effective_teams: list[str] = None
):
    """Patch AstroConnector.get_user to return a user whose teams match the given codes.

    effective_teams is accepted for backward compat but ignored — SecurityHandler
    computes it from the DB at runtime.
    """
    return mocker.patch(
        "ei.cmpe.cmpe_api.lib.astro.connector.AstroConnector.get_user",
        return_value=AstroUser(
            persoid=make_persoid(),
            teams=[
                AstroTeamUser(
                    code=code,
                    official_team=(code == official_team),
                    manager=False,
                    external=False,
                )
                for code in team_codes
            ],
        ),
    )


@fixture
def mock_astro_user(mocker, make_persoid):
    def _mock(team_codes: list[str], official_team: str, effective_teams: list[str] = None):
        return _mock_user_with_teams(mocker, make_persoid, team_codes, official_team, effective_teams)

    return _mock


# ENVIRONMENT=LOCAL dans .env.test déclenche setup_dev_overrides() pendant l'import de app.py
app.dependency_overrides.pop(admin_authorization, None)
app.dependency_overrides.pop(user_authorization, None)

DB_URL = "sqlite:///:memory:"
engine = create_engine(DB_URL, connect_args={"check_same_thread": False}, poolclass=StaticPool)
Session = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)

Base.metadata.create_all(bind=engine)


@fixture(autouse=True)
def _override_get_db(session):
    def _get_db():
        yield session

    app.dependency_overrides[get_db] = _get_db
    yield


pytest_plugins = (
    "tests.fixtures.config",
    "tests.fixtures.files",
    "tests.fixtures.handlers",
    "tests.fixtures.lib",
    "tests.fixtures.orm",
    "tests.fixtures.service",
    "tests.fixtures.mock",
)


def clear_settings_cache():
    get_artifactory_settings.cache_clear()
    get_astro_settings.cache_clear()
    get_rhbk_settings.cache_clear()
    get_rhsso_settings.cache_clear()
    get_database_settings.cache_clear()
    get_settings.cache_clear()
    get_terraform_settings.cache_clear()
    get_vault_settings.cache_clear()


@fixture
def background_tasks():
    yield BackgroundTasks()


@fixture
def clear_get_settings_cache():
    clear_settings_cache()
    yield
    clear_settings_cache()


@fixture
def client():
    yield TestClient(app)


@fixture(scope="session")
def faker():
    return Faker()


@fixture(scope="function")
def session():
    session = Session()
    try:
        yield session
    finally:
        session.rollback()
        session.close()


@fixture(autouse=True, scope="session")
def init_tables():
    Base.metadata.create_all(engine)
    yield
    Base.metadata.drop_all(engine)


@fixture(autouse=True, scope="function")
def clear_tables(session):
    yield
    session.rollback()
    for table in reversed(Base.metadata.sorted_tables):
        session.execute(text(f"DELETE FROM {table.name};"))
        session.commit()


@fixture
def headers(make_jwt) -> Dict[str, str]:
    yield {"Authorization": f"Bearer {make_jwt()}"}


@fixture(autouse=True)
def init_env_file(clear_get_settings_cache):
    os.environ["CONFIG_PATH"] = "config"
    os.environ["ENV_FILE"] = ".env.test"
    yield


@fixture
def input_form(faker) -> Dict[str, Any]:
    n = faker.random_int(3, 10)
    input_types = {"boolean": faker.boolean, "integer": faker.random_int, "string": faker.word}
    template = []
    for i in range(n):
        input_type, faker_method = faker.random_element(input_types.items())
        values = [faker_method() for _ in range(5)]
        template.append(
            {
                "name": faker.word(),
                "type": input_type,
                "required": faker.boolean(),
                "description": faker.sentence(),
                "default": faker.random_element(values) if input_type == "string" else None,
                "values": values if input_type == "string" else [],
            }
        )
    yield {"template": template, "options": None}


@fixture
def make_persoid(faker):
    def _make_persoid():
        return faker.bothify("????????").upper()

    yield _make_persoid


@fixture
def make_jwt(faker):
    def _make_jwt():
        return "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.mocked.payload.signature"

    yield _make_jwt


@fixture
def make_team_code(faker):
    def _make_team_code():
        return faker.bothify("#?##").upper()

    yield _make_team_code


@fixture
def temp_directory() -> str:
    yield tempfile.mkdtemp()


@fixture
def temp_file():
    with tempfile.NamedTemporaryFile() as file:
        yield file.name


@fixture
def team_code_admin(faker) -> str:
    yield random.choice(["3P30"])


@fixture
def user(make_persoid, make_team_code, astro_team_in_db) -> User:
    yield User(
        persoid=make_persoid(),
        teams=[make_team_code(), astro_team_in_db.name, make_team_code()],
        effective_teams=[astro_team_in_db.name],
        level=SecurityLevel.ADMIN,
        official_team=astro_team_in_db.name,
    )


@fixture
def pagination_parameters(faker) -> Dict[str, int]:
    return {"page_number": faker.random_int(min=1, max=100), "page_size": faker.random_int(min=1, max=50)}


@fixture
def init_artifact_path_env_var():
    temp_dir = tempfile.mkdtemp()
    os.environ["ARTIFACT_BASE_PATH"] = str(temp_dir)
    yield
    shutil.rmtree(temp_dir)
