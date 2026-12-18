from pytest import fixture

from ei.cmpe.cmpe_api.handlers import AllowedTeamHandler


@fixture
def allowed_team_handler(session) -> AllowedTeamHandler:
    yield AllowedTeamHandler(session)
