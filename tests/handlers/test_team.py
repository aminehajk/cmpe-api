"""
Test module of AstroTeamHandler
"""

from fastapi import HTTPException
from pytest import fixture, mark, raises

from ei.cmpe.cmpe_api.handlers import AstroTeamHandler
from ei.cmpe.cmpe_api.orm.crud import AstroTeamCRUD
from ei.cmpe.cmpe_api.schemas import AstroTeamWrite


class TestAstroTeamHandler:
    @fixture
    def astro_team_handler(self, session) -> AstroTeamHandler:
        yield AstroTeamHandler(session)

    def test_init(self, session):
        astro_team_handler = AstroTeamHandler(session)
        assert astro_team_handler
        assert isinstance(astro_team_handler.crud, AstroTeamCRUD)

    def test_create_in_db(self, make_team_code, astro_team_handler):
        astro_team_schema = AstroTeamWrite(name=make_team_code())

        astro_team = astro_team_handler.create_in_db(astro_team_schema)
        assert astro_team.name == astro_team_schema.name

    def test_create_in_db_duplicate(self, astro_team_in_db, astro_team_handler):
        astro_team_schema = AstroTeamWrite(name=astro_team_in_db.name)
        with raises(HTTPException):
            astro_team_handler.create_in_db(astro_team_schema)

    def test_delete_in_db(self, astro_team_in_db, astro_team_crud, astro_team_handler):
        astro_team_handler.delete_in_db(astro_team_in_db.name)
        assert not astro_team_crud.get(astro_team_in_db.name)

    def test_delete_in_db_not_found(self, faker, astro_team_handler):
        fake_team_code = faker.bothify("#?##").upper()
        with raises(HTTPException):
            astro_team_handler.delete_in_db(fake_team_code)

    def test_fetch_in_db(self, astro_team_in_db, astro_team_handler):
        teams = astro_team_handler.fetch_in_db()
        assert teams
        assert len(teams) > 0
        assert astro_team_in_db in teams

    def test_get_in_db(self, astro_team_in_db, astro_team_handler):
        team = astro_team_handler.get_in_db(astro_team_in_db.name)
        assert team.name == astro_team_in_db.name

    def test_get_in_db_not_found(self, faker, astro_team_handler):
        with raises(HTTPException):
            astro_team_handler.get_in_db(faker.bothify("#?##").upper())

    def test_update_in_db(self, faker, astro_team_in_db, astro_team_handler):
        new_team_code = faker.bothify("#?##").upper()
        astro_team_schema = AstroTeamWrite(name=new_team_code)

        assert astro_team_in_db.name != new_team_code

        team_db = astro_team_handler.update_in_db(astro_team_in_db.name, astro_team_schema)

        assert team_db.name == new_team_code

    @mark.parametrize("astro_teams_in_db", [2], indirect=True)
    def test_update_in_db_already_exists(
        self,
        astro_teams_in_db,
        astro_team_handler,
    ):
        astro_team_1, astro_team_2 = astro_teams_in_db

        with raises(HTTPException):
            astro_team_handler.update_in_db(astro_team_1.name, AstroTeamWrite(name=astro_team_2.name))

    def test_update_in_db_not_found(
        self,
        faker,
        astro_team_handler,
    ):
        fake_team_code = faker.bothify("#?##").upper()
        astro_team_schema = AstroTeamWrite(name=faker.bothify("#?##").upper())

        with raises(HTTPException):
            astro_team_handler.update_in_db(fake_team_code, astro_team_schema)

    def test_fetch_for_teams(self, astro_team_in_db, astro_team_handler):
        teams = astro_team_handler.fetch_for_teams([astro_team_in_db.name])
        assert astro_team_in_db in teams

    def test_fetch_for_teams_no_match(self, make_team_code, astro_team_handler):
        teams = astro_team_handler.fetch_for_teams([make_team_code()])
        assert list(teams) == []

    def test_fetch_for_teams_excludes_other_teams(self, session, astro_team_in_db, astro_team_handler, make_team_code):
        other_name = make_team_code()
        from ei.cmpe.cmpe_api.orm.crud import AstroTeamCRUD

        AstroTeamCRUD(session).add(other_name)
        session.commit()

        teams = astro_team_handler.fetch_for_teams([astro_team_in_db.name])

        names = [t.name for t in teams]
        assert astro_team_in_db.name in names
        assert other_name not in names
