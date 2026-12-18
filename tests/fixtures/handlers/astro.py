from pytest import fixture

from ei.cmpe.cmpe_api.handlers.astro import AstroHandler, AstroUser
from ei.cmpe.cmpe_api.lib.astro.user import AstroTeamUser


@fixture
def astro_handler(session, clear_get_settings_cache, init_env_file, astro_connector) -> AstroHandler:
    yield AstroHandler(astro_connector=astro_connector, session=session)


@fixture
def mock_astro_handler_get_user(mocker, mock_astro_connector_get_user):
    func = mocker.patch(
        "ei.cmpe.cmpe_api.handlers.astro.AstroHandler.get_user", return_value=mock_astro_connector_get_user.return_value
    )
    yield func


@fixture
def mock_astro_handler_get_user_admin(mock_astro_handler_get_user):
    yield mock_astro_handler_get_user


@fixture
def mock_astro_handler_get_user_allowed(faker, mock_astro_handler_get_user, allowed_team_in_db):
    mock_astro_handler_get_user.return_value.teams = [
        AstroTeamUser(
            code=allowed_team_in_db.code, manager=faker.boolean(), external=faker.boolean(), official_team=True
        )
    ]
    yield mock_astro_handler_get_user


@fixture
def mock_astro_handler_get_user_not_allowed(faker, make_persoid, make_team_code, mock_astro_handler_get_user):
    admin_codes = {"3P30", "3P40"}
    code = make_team_code()
    while code in admin_codes:
        code = make_team_code()
    mock_astro_handler_get_user.return_value = AstroUser(
        persoid=make_persoid(),
        teams=[AstroTeamUser(code=code, manager=faker.boolean(), external=faker.boolean(), official_team=True)],
    )
    yield mock_astro_handler_get_user
