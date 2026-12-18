"""
Module definition of various mock fixture
"""

from fastapi import Request
from pytest import fixture

from ei.cmpe.cmpe_api.dependencies.security import SecurityHandler


@fixture
def mock_background_tasks_add_task(mocker):
    func = mocker.patch("fastapi.BackgroundTasks.add_task")
    yield func


@fixture
def mock_commit(session, mocker):
    func = mocker.patch("sqlalchemy.orm.Session.commit")
    yield func
    session.rollback()


@fixture
def mock_flush(session, mocker):
    func = mocker.patch("sqlalchemy.orm.Session.flush")
    yield func


@fixture
def mock_rollback(session, mocker):
    func = mocker.patch("sqlalchemy.orm.Session.rollback")
    yield func


@fixture
def mock_request(faker, mocker, make_jwt) -> Request:
    """
    Mock a FastAPI request with a Bearer JWT Authorization header.
    The jwt_payload will be injected by mock_validate_jwt during the test.
    """
    cls = mocker.patch("fastapi.Request", create=True)
    request = cls()
    request.headers = {"Authorization": f"Bearer {make_jwt()}"}
    yield request


@fixture
def mock_requests_delete(mocker):
    func = mocker.patch("requests.delete")
    yield func


@fixture
def mock_requests_get(mocker):
    func = mocker.patch("requests.get")
    yield func


@fixture
def mock_requests_patch(mocker):
    func = mocker.patch("requests.patch")
    yield func


@fixture
def mock_requests_post(mocker):
    func = mocker.patch("requests.post")
    yield func


@fixture
def mock_requests_put(mocker):
    func = mocker.patch("requests.put")
    yield func


@fixture
def mock_reverse_proxy(mocker):
    func = mocker.patch("ei.cmpe.cmpe_api.security.reverse_proxy.ReverseProxy.__call__")
    yield func


@fixture
def mock_time_sleep(mocker):
    func = mocker.patch("time.sleep")
    yield func


@fixture
def make_rhsso_user(mocker, mock_astro_connector_get_user):
    """
    Mock d'un utilisateur RHBK pour les tests d'endpoint auth.
    Retourne un MagicMock avec .username positionné sur le persoid de l'utilisateur mocké.
    """
    user = mock_astro_connector_get_user.return_value
    mock_user = mocker.MagicMock()
    mock_user.username = user.persoid
    return mock_user


@fixture()
def mock_validate_jwt(mocker):
    """
    Court-circuite la vraie validation JWT RHBK en patchant SecurityHandler.validate_jwt.

    Retourne un MagicMock avec .username = "TESTUSER" simulant un RHBKUser valide,
    sans effectuer d'appel réseau vers Keycloak.
    """
    mock_rhbk_user = mocker.MagicMock()
    mock_rhbk_user.username = "TESTUSER"

    mocked_func = mocker.patch(
        "ei.cmpe.cmpe_api.dependencies.security.SecurityHandler.validate_jwt",
        return_value=mock_rhbk_user,
    )
    yield mocked_func
