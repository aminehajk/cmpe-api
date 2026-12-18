"""
Test module for Astro related, AstroHandler & AstroTeamHandler, dependencies
"""

from ei.cmpe.cmpe_api.dependencies.handlers import get_astro_handler, get_astro_team_handler
from ei.cmpe.cmpe_api.handlers import AstroHandler, AstroTeamHandler


def test_get_astro_handler(astro_connector, session):
    astro_handler_getter = get_astro_handler(astro_connector=astro_connector, session=session)
    assert isinstance(next(astro_handler_getter), AstroHandler)


def test_get_astro_team_handler(session):
    astro_team_handler_getter = get_astro_team_handler(session)
    assert isinstance(next(astro_team_handler_getter), AstroTeamHandler)
