"""
Test module of ProjectHandler
"""

from fastapi import HTTPException
from pytest import fail, raises

from ei.cmpe.cmpe_api.lib import CustomParams
from ei.cmpe.cmpe_api.schemas import ProjectWrite


class TestProjectHandler:
    def test_check_if_team_responsible(self, faker, astro_team_in_db, project_handler):
        team = astro_team_in_db.name
        user_teams = [faker.bothify("#?##"), team, faker.bothify("#?##")]

        try:
            project_handler.check_if_team_responsible(teams=user_teams, responsible_team_name=team)
        except Exception as e:
            raise fail(f"Unexpected Exception : {e}")

    def test_check_if_team_responsible_no_team(self, faker, project_handler):
        user_teams = [faker.bothify("#?##"), faker.bothify("#?##"), faker.bothify("#?##")]

        with raises(HTTPException):
            project_handler.check_if_team_responsible(teams=user_teams, responsible_team_name=faker.bothify("#?##"))

    def test_check_if_team_responsible_not_responsible(self, faker, astro_team_in_db, project_handler):
        user_teams = [faker.bothify("#?##"), faker.bothify("#?##"), faker.bothify("#?##")]

        with raises(HTTPException):
            project_handler.check_if_team_responsible(teams=user_teams, responsible_team_name=faker.bothify("#?##"))

    def test_check_project_is_linked_to_robin(self, faker, astro_team_in_db, project_in_db, project_handler):
        user_teams = [faker.bothify("#?##"), astro_team_in_db.name, faker.bothify("#?##")]

        project_handler.check_project_is_linked_to_robin(project_in_db, user_teams)

    def test_check_project_is_linked_forbidden(self, faker, project_in_db, project_handler):
        user_teams = [faker.bothify("#?##"), faker.bothify("#?##"), faker.bothify("#?##")]

        with raises(HTTPException):
            project_handler.check_project_is_linked_to_robin(project_in_db, user_teams)

    def test_check_responsible_team_success(self, faker, astro_team_in_db, project_in_db, project_handler):
        user_teams = [faker.bothify("#?##"), astro_team_in_db.name, faker.bothify("#?##")]
        project = project_handler.check_responsible_team(project_in_db, user_teams)
        assert project == project_in_db

    def test_check_responsible_team_fail(self, faker, project_in_db, project_handler):
        user_teams = [faker.bothify("#?##"), faker.bothify("#?##"), faker.bothify("#?##")]
        with raises(HTTPException):
            project_handler.check_responsible_team(project_in_db, user_teams)

    def test_check_user_allowed_project(self, project_in_db, project_handler, user):
        try:
            project_handler.check_user_allowed_project(user, project_in_db)
        except Exception as e:
            fail(f"Unexpected exception : {e}")

    def test_create_project(
        self, faker, project_type, project_handler, astro_team_in_db, robin_application_in_db, user
    ):
        project_write = ProjectWrite(
            suffix=faker.word(),
            description=faker.sentence(),
            administration_group=faker.word(),
            distribution_list=faker.word(),
            ad_organizational_unit=faker.word(),
            ci_service_account=faker.word(),
            responsible_team_name=astro_team_in_db.name,
            responsible_robin_name=robin_application_in_db.name,
            type=project_type,
        )

        project = project_handler.create_project(project_write, user)
        assert project.suffix == project_write.suffix
        assert project.description == project_write.description
        assert project.created_by == user.persoid
        assert project.last_updated_by == user.persoid
        assert project.administration_group == project_write.administration_group
        assert project.distribution_list == project_write.distribution_list
        assert project.ad_organizational_unit == project_write.ad_organizational_unit
        assert project.ci_service_account == project_write.ci_service_account
        assert project.responsible_team_name == project_write.responsible_team_name
        assert project.responsible_robin_name == project_write.responsible_robin_name
        assert project.type == project_write.type

    def test_delete_project(self, faker, project_in_db, project_crud, project_handler, user):
        project_handler.delete_project(project_in_db.id, user)
        project = project_crud.get(project_in_db.id)
        assert project.deleted

    def test_fetch(self, faker, project_in_db, project_handler, user):
        params = CustomParams(size=10, page=1)
        projects = project_handler.fetch(params, user)
        assert projects
        assert len(projects.items) > 0

    def test_get_project(self, project_in_db, project_handler, user):
        project = project_handler.get_project(user, project_in_db.id)
        assert project

    def test_get_project_not_found(self, faker, project_handler, user):
        with raises(HTTPException):
            project_handler.get_project(user, faker.random_int())

    def test_get_project_forbidden(self, faker, project_handler, user):
        user.teams = [faker.bothify("#?##"), faker.bothify("#?##")]

        with raises(HTTPException):
            project_handler.get_project(user, faker.random_int())

    def test_get_project_deleted(self, faker, project_in_db, project_handler, user):
        project_in_db.deleted = True
        with raises(HTTPException):
            project_handler.get_project(user, faker.random_int())

    def test_update_project(
        self, faker, project_type, astro_team_in_db, robin_application_in_db, project_in_db, project_handler, user
    ):
        project_schema = ProjectWrite(
            suffix=faker.word(),
            description=faker.sentence(),
            administration_group=faker.word(),
            distribution_list=faker.word(),
            ad_organizational_unit=faker.word(),
            ci_service_account=faker.word(),
            responsible_team_name=astro_team_in_db.name,
            responsible_robin_name=robin_application_in_db.name,
            type=project_type,
        )

        project = project_handler.update_project(project_in_db.id, project_schema, user)

        assert project.suffix == project_schema.suffix
        assert project.description == project_schema.description
        assert project.administration_group == project_schema.administration_group
        assert project.distribution_list == project_schema.distribution_list
        assert project.ad_organizational_unit == project_schema.ad_organizational_unit
        assert project.ci_service_account == project_schema.ci_service_account
        assert project.responsible_team_name == project_schema.responsible_team_name
        assert project.responsible_robin_name == project_schema.responsible_robin_name
