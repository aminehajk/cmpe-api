"""
Test module for BaseProjectHandler
"""

from random import shuffle

from fastapi import HTTPException
from pytest import fixture, mark, raises

from ei.cmpe.cmpe_api.handlers.project import BaseProjectHandler
from ei.cmpe.cmpe_api.orm.crud import ProjectCRUD
from ei.cmpe.cmpe_api.schemas import ProjectWrite
from ei.cmpe.cmpe_api.utils import build_project_name


class TestBaseProjectHandler:
    @fixture
    def project_write(self, faker, astro_team_in_db, robin_application_in_db, make_project_type) -> ProjectWrite:
        project_type = make_project_type()

        yield ProjectWrite(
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

    def test_init(self, session):
        base_project_handler = BaseProjectHandler(session)
        assert base_project_handler
        assert isinstance(base_project_handler.crud, ProjectCRUD)

    def test_check_project_deletion_status_success(self, faker, project_in_db, base_project_handler):
        project = base_project_handler.check_project_deletion_status(project_in_db)
        assert project == project_in_db

    def test_check_project_deletion_status_fail(self, faker, project_in_db, base_project_handler):
        project_in_db.deleted = True
        with raises(HTTPException):
            base_project_handler.check_project_deletion_status(project_in_db)

    def test_check_project_responsible_team_success(self, faker, astro_team_in_db, project_in_db, base_project_handler):
        project = base_project_handler.check_project_responsible_team(project_in_db, astro_team_in_db.name)
        assert project == project_in_db

    def test_check_project_responsible_team_fail(self, faker, project_in_db, base_project_handler):
        with raises(HTTPException):
            base_project_handler.check_project_responsible_team(project_in_db, faker.bothify("#?##"))

    def test_check_project_responsible_teams_success(
        self, faker, astro_team_in_db, project_in_db, base_project_handler
    ):
        user_teams = [astro_team_in_db.name, faker.bothify("#?##"), faker.bothify("#?##")]
        shuffle(user_teams)  # Shuffling the data

        project = base_project_handler.check_project_responsible_teams(project_in_db, user_teams)
        assert project == project_in_db

    def test_check_project_responsible_teams_fail(self, faker, project_in_db, base_project_handler):
        user_teams = [faker.bothify("#?##"), faker.bothify("#?##"), faker.bothify("#?##")]
        shuffle(user_teams)  # Shuffling the data

        with raises(HTTPException):
            base_project_handler.check_project_responsible_teams(project_in_db, user_teams)

    def test_create_in_db(self, base_project_handler, project_write, mock_astro_handler_get_user_allowed):
        user = mock_astro_handler_get_user_allowed.return_value
        project = base_project_handler.create_in_db(project_write, user)
        assert project.name == build_project_name(
            project_type=project_write.type,
            responsible_team_name=project_write.responsible_team_name,
            responsible_robin_name=project_write.responsible_robin_name,
            suffix=project_write.suffix,
        )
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

    def test_create_in_db_duplicate(self, project_in_db, base_project_handler, mock_astro_handler_get_user_allowed):
        user = mock_astro_handler_get_user_allowed.return_value
        project_write = ProjectWrite(
            suffix=project_in_db.suffix,
            description=project_in_db.description,
            administration_group=project_in_db.administration_group,
            distribution_list=project_in_db.distribution_list,
            ad_organizational_unit=project_in_db.ad_organizational_unit,
            ci_service_account=project_in_db.ci_service_account,
            responsible_team_name=project_in_db.responsible_team_name,
            responsible_robin_name=project_in_db.responsible_robin_name,
            type=project_in_db.type,
        )

        with raises(HTTPException):
            base_project_handler.create_in_db(project_write, user)

    def test_delete_in_db(self, project_crud, project_in_db, base_project_handler):
        base_project_handler.delete_in_db(project_in_db.id)
        assert project_crud.get(project_in_db.id) is None

    def test_delete_in_db_not_found(self, faker, base_project_handler):
        project_id = faker.random_int()
        with raises(HTTPException):
            base_project_handler.delete_in_db(project_id)

    def test_fetch_in_db(self, project_in_db, base_project_handler):
        projects = base_project_handler.fetch_in_db()
        assert projects
        assert len(projects) > 0
        assert project_in_db in projects

    def test_get_in_db(self, project_in_db, base_project_handler):
        project = base_project_handler.get_in_db(project_in_db.id)
        assert project.id == project_in_db.id

    def test_get_in_db_not_found(self, faker, base_project_handler):
        project_id = faker.random_int()

        with raises(HTTPException):
            base_project_handler.get_in_db(project_id)

    def test_update_in_db(self, faker, project_in_db, base_project_handler, user):
        expected_description = faker.sentence()

        project_write = ProjectWrite(
            suffix=project_in_db.suffix,
            description=expected_description,
            administration_group=project_in_db.administration_group,
            distribution_list=project_in_db.distribution_list,
            ad_organizational_unit=project_in_db.ad_organizational_unit,
            ci_service_account=project_in_db.ci_service_account,
            responsible_team_name=project_in_db.responsible_team_name,
            responsible_robin_name=project_in_db.responsible_robin_name,
            type=project_in_db.type,
        )

        assert project_in_db.description != expected_description

        project = base_project_handler.update_in_db(project_in_db.id, project_write, user)

        assert project.description == expected_description

    def test_update_in_db_not_found(self, faker, base_project_handler, project_write, user):
        project_id = faker.random_int()

        with raises(HTTPException):
            base_project_handler.update_in_db(project_id, project_write, user)

    @mark.parametrize("astro_teams_in_db, projects_in_db", [(2, 2)], indirect=True)
    def test_update_in_db_already_exists(
        self, faker, session, astro_teams_in_db, projects_in_db, base_project_handler, project_write, user
    ):
        project_1, project_2 = projects_in_db

        project_write.responsible_team_name = project_2.responsible_team_name
        project_write.responsible_robin_name = project_2.responsible_robin_name
        project_write.suffix = project_2.suffix
        project_write.administration_group = project_2.administration_group
        project_write.distribution_list = project_2.distribution_list
        project_write.ad_organizational_unit = project_2.ad_organizational_unit
        project_write.ci_service_account = project_2.ci_service_account
        project_write.type = project_2.type

        with raises(HTTPException):
            base_project_handler.update_in_db(project_1.id, project_write, user)

    def test_update_in_db_project_deleted(
        self, faker, session, project_in_db, base_project_handler, project_write, user
    ):
        project_in_db.deleted = True
        session.commit()

        with raises(HTTPException):
            base_project_handler.update_in_db(project_in_db.id, project_write, user)
