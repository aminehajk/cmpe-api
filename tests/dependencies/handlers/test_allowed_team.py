"""
Test module for AllowedTeam dependencies
"""

from ei.cmpe.cmpe_api.dependencies.handlers import get_allowed_team_handler
from ei.cmpe.cmpe_api.handlers import AllowedTeamHandler


def test_get_allowed_team_handler(session):
    allowed_team_handler_getter = get_allowed_team_handler(session=session)
    assert isinstance(next(allowed_team_handler_getter), AllowedTeamHandler)
