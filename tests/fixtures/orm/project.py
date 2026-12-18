"""
Module for the definition of Project related fixtures
"""

from typing import List

from pytest import fixture

from ei.cmpe.cmpe_api.orm.crud import ProjectCRUD
from ei.cmpe.cmpe_api.orm.models import Project
from ei.cmpe.cmpe_api.orm.types import ProjectTypeEnum
from ei.cmpe.cmpe_api.utils import build_project_name


@fixture
def project_crud(session) -> ProjectCRUD:
    yield ProjectCRUD(session)


@fixture
def project(faker, astro_team, project_type, robin_application) -> Project:
    suffix = faker.word()

    name = build_project_name(
        project_type=project_type,
        responsible_team_name=astro_team.name,
        responsible_robin_name=robin_application.name,
        suffix=suffix,
    )

    yield Project(
        id=faker.random_int(),
        name=name,
        suffix=suffix,
        description=faker.sentence(),
        added_at=faker.date_time(),
        updated_at=faker.date_time(),
        deleted=faker.boolean(),
        responsible_team_name=astro_team.name,
        responsible_robin_name=robin_application.name,
        type=project_type,
    )


@fixture
def project_in_db(
    faker, session, astro_team_in_db, robin_application_in_db, project_type, project_crud, make_persoid
) -> Project:
    suffix = faker.word()

    name = build_project_name(
        project_type=project_type,
        responsible_team_name=astro_team_in_db.name,
        responsible_robin_name=robin_application_in_db.name,
        suffix=suffix,
    )

    project_in_db = project_crud.get_from_name(name)
    if not project_in_db:
        project_in_db = project_crud.add(
            name=name,
            suffix=suffix,
            description=faker.sentence(),
            created_by=make_persoid(),
            last_updated_by=make_persoid(),
            administration_group=faker.word(),
            distribution_list=faker.word(),
            ad_organizational_unit=faker.word(),
            ci_service_account=faker.word(),
            responsible_team_name=astro_team_in_db.name,
            responsible_robin_name=robin_application_in_db.name,
            project_type=project_type,
        )
        session.commit()

    yield project_in_db

    project_crud.delete(project_in_db)
    session.commit()


@fixture
def projects_in_db(
    request, faker, session, astro_teams_in_db, robin_application_in_db, make_project_type, project_crud, make_persoid
) -> List[Project]:
    n = request.param

    projects = []
    for i in range(n):
        astro_team = astro_teams_in_db[i]

        suffix = faker.word()
        project_type = make_project_type()

        name = build_project_name(  # TODO During test it sometimes generates duplicated name
            project_type=project_type,
            responsible_team_name=astro_team.name,
            responsible_robin_name=robin_application_in_db.name,
            suffix=suffix,
        )
        # name = faker.word()

        project = project_crud.get_from_name(name)
        if not project:
            project = project_crud.add(
                name=name,
                suffix=suffix,
                description=faker.sentence(),
                created_by=make_persoid(),
                last_updated_by=make_persoid(),
                administration_group=faker.word(),
                distribution_list=faker.word(),
                ad_organizational_unit=faker.word(),
                ci_service_account=faker.word(),
                responsible_team_name=astro_team.name,
                responsible_robin_name=robin_application_in_db.name,
                project_type=project_type,
            )
            projects.append(project)
    session.commit()

    yield projects

    for project in projects:
        project_crud.delete(project)
    session.commit()
