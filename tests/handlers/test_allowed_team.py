"""
Test module of AllowedTeamHandler
"""

from fastapi import HTTPException
from pytest import raises

from ei.cmpe.cmpe_api.handlers import AllowedTeamHandler
from ei.cmpe.cmpe_api.orm.crud import AllowedTeamCRUD
from ei.cmpe.cmpe_api.schemas import AllowedTeamWrite


class TestAllowedTeamHandler:
    def test_init(self, session):
        allowed_team_handler = AllowedTeamHandler(session)
        assert allowed_team_handler
        assert isinstance(allowed_team_handler.crud, AllowedTeamCRUD)

    def test_create_in_db(self, allowed_team_handler, make_team_code):
        data = AllowedTeamWrite(code=make_team_code())

        allowed_team = allowed_team_handler.create_in_db(data)
        assert allowed_team.code == allowed_team.code
        assert allowed_team.added_at is not None
        assert allowed_team.updated_at is not None

    def test_create_in_db_duplicate(self, allowed_team_in_db, allowed_team_handler):
        data = AllowedTeamWrite(code=allowed_team_in_db.code)
        with raises(HTTPException):
            allowed_team_handler.create_in_db(data)

    def test_delete_in_db(self, allowed_team_in_db, allowed_team_handler):
        allowed_team_handler.delete_in_db(allowed_team_in_db.code)
        assert not allowed_team_handler.crud.get(allowed_team_in_db.code)

    def test_delete_in_db_not_found(self, allowed_team_handler, make_team_code):
        code = make_team_code()
        with raises(HTTPException):
            allowed_team_handler.delete_in_db(code)

    def test_fetch_in_db(self, allowed_team_in_db, allowed_team_handler):
        allowed_teams = allowed_team_handler.fetch_in_db()
        assert allowed_teams
        assert len(allowed_teams) > 0
        assert allowed_team_in_db in allowed_teams

    def test_get_in_db(self, allowed_team_in_db, allowed_team_handler):
        allowed_team = allowed_team_handler.get_in_db(allowed_team_in_db.code)
        assert allowed_team.code == allowed_team_in_db.code

    def test_get_in_db_not_found(self, allowed_team_handler, make_team_code):
        code = make_team_code()
        with raises(HTTPException):
            allowed_team_handler.get_in_db(code)
