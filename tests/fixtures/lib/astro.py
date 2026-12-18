from pytest import fixture

from ei.cmpe.cmpe_api.lib.astro import AstroConnector
from ei.cmpe.cmpe_api.lib.astro.user import AstroTeamUser, AstroUser


@fixture
def astro_connector(clear_get_settings_cache, init_env_file) -> AstroConnector:
    yield AstroConnector()


@fixture
def mock_astro_connector_get_user(faker, mocker, make_persoid, team_code_admin):
    func = mocker.patch(
        "ei.cmpe.cmpe_api.lib.astro.connector.AstroConnector.get_user",
        return_value=AstroUser(
            persoid=make_persoid(),
            teams=[
                AstroTeamUser(
                    code=team_code_admin, manager=faker.boolean(), external=faker.boolean(), official_team=True
                )
            ],
        ),
    )
    yield func


@fixture
def mock_astro_connector_get_structure_from_origin_code(faker, mocker, astro_structure_from_origin_code_json):
    func = mocker.patch(
        "ei.cmpe.cmpe_api.lib.astro.connector.AstroConnector.get_structure_from_origin_code",
        return_value=astro_structure_from_origin_code_json,
    )
    yield func
