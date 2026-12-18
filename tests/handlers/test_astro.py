from fastapi import HTTPException
from pytest import fixture, raises

from ei.cmpe.cmpe_api.handlers.astro import AstroHandler
from ei.cmpe.cmpe_api.lib.astro.user import AstroTeamUser, AstroUser


class TestAstroHandler:
    @fixture
    def expected_user(self, faker, make_persoid, make_team_code) -> AstroUser:
        yield AstroUser(
            persoid=make_persoid(),
            teams=[AstroTeamUser(code=make_team_code(), external=True, manager=False, official_team=True)],
        )

    @fixture
    def mock_astro_connector_get_user(self, mock_astro_connector_get_user, expected_user):
        mock_astro_connector_get_user.return_value = expected_user
        yield mock_astro_connector_get_user

    def test_init(self, clear_get_settings_cache, init_env_file, astro_connector, vault):
        astro_handler = AstroHandler(astro_connector, vault)
        assert astro_handler.astro_connector == astro_connector

    def test_get_user(self, mock_astro_connector_get_user, expected_user, astro_handler):
        persoid = expected_user.persoid
        astro_user = astro_handler.get_user(persoid)

        assert astro_user
        assert astro_user.persoid == expected_user.persoid
        assert astro_user.get_team_names() == expected_user.get_team_names()

    def test_get_user_bad_request(self, mock_astro_connector_get_user, astro_handler):
        persoid = ""

        with raises(HTTPException):
            astro_handler.get_user(persoid)
