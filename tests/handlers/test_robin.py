"""
Test module of RobinApplicationHandler
"""

from random import shuffle

from fastapi import HTTPException
from pytest import fixture, raises

from ei.cmpe.cmpe_api.handlers import AstroTeamHandler
from ei.cmpe.cmpe_api.handlers.robin import RobinApplicationHandler
from ei.cmpe.cmpe_api.orm.crud import RobinApplicationCRUD
from ei.cmpe.cmpe_api.schemas import RobinWrite


class TestRobinApplicationHandler:
    @fixture
    def robin_application_handler(self, session) -> RobinApplicationHandler:
        yield RobinApplicationHandler(session)

    def test_init(self, session):
        robin_application_handler = RobinApplicationHandler(session)
        assert robin_application_handler
        assert isinstance(robin_application_handler.crud, RobinApplicationCRUD)
        assert isinstance(robin_application_handler.astro_handler, AstroTeamHandler)

    def test_check_astro_team_success(self, astro_team_in_db, robin_application_in_db, robin_application_handler):
        robin_application = robin_application_handler.check_astro_team(robin_application_in_db, astro_team_in_db.name)
        assert robin_application == robin_application_in_db

    def test_check_astro_team_fail(self, faker, robin_application_in_db, robin_application_handler):
        with raises(HTTPException):
            robin_application_handler.check_astro_team(robin_application_in_db, faker.bothify("#?##").upper())

    def test_check_astro_teams_success(
        self, faker, astro_team_in_db, robin_application_in_db, robin_application_handler
    ):
        user_teams = [astro_team_in_db.name, faker.bothify("#?##"), faker.bothify("#?##")]
        shuffle(user_teams)  # Shuffling the data

        robin_application = robin_application_handler.check_astro_teams(robin_application_in_db, user_teams)
        assert robin_application == robin_application_in_db

    def test_check_astro_teams_fail(self, faker, robin_application_in_db, robin_application_handler):
        user_teams = [faker.bothify("#?##"), faker.bothify("#?##"), faker.bothify("#?##")]
        shuffle(user_teams)  # Shuffling the data

        with raises(HTTPException):
            robin_application_handler.check_astro_teams(robin_application_in_db, user_teams)

    def test_create_in_db(self, astro_team_in_db, robin_application, robin_application_handler):
        robin_application_schema = RobinWrite(
            name=robin_application.name,
            description=robin_application.description,
            astro_team_name=astro_team_in_db.name,
        )

        robin_application_db = robin_application_handler.create_in_db(robin_application_schema)

        assert robin_application_db.name == robin_application_schema.name
        assert robin_application_db.description == robin_application_schema.description
        assert robin_application_db.astro_team_name == astro_team_in_db.name

    def test_create_in_db_duplicate(self, robin_application_in_db, robin_application_handler):
        robin_application_schema = RobinWrite(
            name=robin_application_in_db.name,
            description=robin_application_in_db.description,
            astro_team_name=robin_application_in_db.astro_team_name,
        )

        with raises(HTTPException):
            robin_application_handler.create_in_db(robin_application_schema)

    def test_create_in_db_astro_team_not_found(self, faker, robin_application_handler):
        name = faker.bothify("####").upper()
        astro_team_name = faker.bothify("?#??").upper()
        description = faker.sentence()

        robin_application_schema = RobinWrite(name=name, description=description, astro_team_name=astro_team_name)

        with raises(HTTPException):
            robin_application_handler.create_in_db(robin_application_schema)

    def test_delete_in_db(self, robin_application_crud, robin_application_in_db, robin_application_handler):
        robin_application_handler.delete_in_db(robin_application_in_db.name)
        assert robin_application_crud.get(robin_application_in_db.name) is None

    def test_delete_in_db_not_found(self, faker, robin_application_handler):
        robin_application_name = faker.bothify("####").upper()
        with raises(HTTPException):
            robin_application_handler.delete_in_db(robin_application_name)

    def test_fetch_in_db(self, robin_application_in_db, robin_application_handler):
        team = robin_application_in_db.astro_team_name
        robin_applications = robin_application_handler.fetch_in_db(team)
        assert robin_applications
        assert robin_application_in_db in robin_applications

    def test_fetch_in_db(self, robin_application_in_db, robin_application_handler):
        robin_applications = robin_application_handler.fetch_in_db()
        assert robin_applications
        assert len(robin_applications) > 0
        assert robin_application_in_db in robin_applications

    def test_get_in_db(self, robin_application_in_db, robin_application_handler):
        robin_application = robin_application_handler.get_in_db(robin_application_in_db.name)
        assert robin_application.name == robin_application_in_db.name
        assert robin_application.description == robin_application_in_db.description
        assert robin_application.astro_team_name == robin_application_in_db.astro_team_name

    def test_get_in_db_not_found(self, faker, robin_application_handler):
        robin_application_name = faker.bothify("####").upper()

        with raises(HTTPException):
            robin_application_handler.get_in_db(robin_application_name)

    def test_update_in_db(self, faker, robin_application_in_db, robin_application_handler):
        expected_description = faker.sentence()

        robin_application_schema = RobinWrite(
            name=robin_application_in_db.name,
            description=expected_description,
            astro_team_name=robin_application_in_db.astro_team_name,
        )

        assert robin_application_in_db.description != expected_description

        robin_application = robin_application_handler.update_in_db(
            robin_application_in_db.name, robin_application_schema
        )

        assert robin_application.description == expected_description

    def test_update_in_db_robin_application_not_found(self, faker, robin_application_handler):
        robin_application_name = faker.bothify("####").upper()

        robin_application_schema = RobinWrite(
            name=robin_application_name, description=faker.sentence(), astro_team_name=faker.bothify("?#??").upper()
        )

        with raises(HTTPException):
            robin_application_handler.update_in_db(robin_application_name, robin_application_schema)

    def test_update_in_db_astro_team_not_found(
        self, faker, session, robin_application_in_db, robin_application_handler
    ):
        robin_application_schema = RobinWrite(
            name=robin_application_in_db.name,
            description=faker.sentence(),
            astro_team_name=faker.bothify("?#??").upper(),
        )

        with raises(HTTPException):
            robin_application_handler.update_in_db(robin_application_in_db.name, robin_application_schema)

    def test_fetch_in_db_for_teams(self, robin_application_in_db, robin_application_handler):
        teams = [robin_application_in_db.astro_team_name]
        result = robin_application_handler.fetch_in_db_for_teams(teams)
        assert robin_application_in_db in result

    def test_fetch_in_db_for_teams_no_match(self, faker, robin_application_in_db, robin_application_handler):
        unknown_teams = [faker.bothify("#?##").upper(), faker.bothify("#?##").upper()]
        result = robin_application_handler.fetch_in_db_for_teams(unknown_teams)
        assert not result

    def test_fetch_in_db_for_teams_includes_all_matching_teams(self, faker, session, robin_application_handler):
        """Robins from multiple teams are all returned in a single call."""
        from ei.cmpe.cmpe_api.orm.crud import AstroTeamCRUD
        from ei.cmpe.cmpe_api.orm.crud import RobinApplicationCRUD

        team_crud = AstroTeamCRUD(session)
        robin_crud = RobinApplicationCRUD(session)

        code_a = faker.bothify("#?##").upper()
        code_b = faker.bothify("#?##").upper()
        team_crud.add(code_a)
        team_crud.add(code_b)
        robin_a = robin_crud.add(
            name=faker.bothify("####").upper(), description=faker.sentence(), astro_team_name=code_a
        )
        robin_b = robin_crud.add(
            name=faker.bothify("####").upper(), description=faker.sentence(), astro_team_name=code_b
        )
        session.commit()

        result = robin_application_handler.fetch_in_db_for_teams([code_a, code_b])

        assert robin_a in result
        assert robin_b in result
