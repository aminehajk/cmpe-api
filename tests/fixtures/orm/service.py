"""
Module for the definition of Service related fixtures
"""

from typing import Any, Dict, List

from pytest import fixture

from ei.cmpe.cmpe_api.orm.crud import ServiceCRUD
from ei.cmpe.cmpe_api.orm.models import Service


@fixture
def make_service_input_form(faker):
    def _make_service_input_form():
        n = faker.random_int(3, 10)

        input_types = {"boolean": faker.boolean, "integer": faker.random_int, "string": faker.word}

        template = []
        for i in range(n):
            input_type, faker_method = faker.random_element(input_types.items())
            values = [faker_method() for _ in range(5)]
            required = faker.boolean()

            template_dict = {
                "name": faker.word(),
                "type": input_type,
                "required": required,
                "description": faker.sentence(),
            }
            if not required:
                template_dict["default"] = faker.random_element(values)

            template.append(template_dict)
        return template

    return _make_service_input_form


@fixture
def service(faker, make_service_input_form, astro_team, platform, service_category, tool, service_stage) -> Service:
    yield Service(
        id=faker.random_int(),
        name=faker.word(),
        artifactory_url=faker.uri(),
        version=faker.random_int(),
        input_form=make_service_input_form(),
        owner_team_name=astro_team.name,
        platform=platform,
        category=service_category,
        tool=tool,
        pipeline=faker.word(),
        stage=service_stage,
    )


@fixture
def service_crud(session) -> ServiceCRUD:
    yield ServiceCRUD(session)


@fixture
def service_in_db(
    faker, astro_team_in_db, platform, service_category, tool, make_service_input_form, service_crud, service_stage
) -> Service:
    service = service_crud.add(
        name=faker.word()[:25],
        artifactory_url=f"/{faker.word()}/{faker.word()}/artifactory_example.tar.gz",
        version=faker.word()[:6],
        input_form=make_service_input_form(),
        owner_team_name=astro_team_in_db.name,
        platform=platform,
        service_category=service_category,
        tool=tool,
        pipeline=faker.word(),
        stage=service_stage,
    )
    service_crud.commit()

    yield service

    existing = service_crud.get(service.id)
    if existing:
        service_crud.delete(existing)
        service_crud.commit()


@fixture
def services_in_db(
    request,
    faker,
    astro_team_in_db,
    platform,
    service_category,
    tool,
    make_service_input_form,
    service_crud,
    service_stage,
) -> List[Service]:
    n = request.param

    services = []
    for i in range(n):
        name = faker.word()[:25]
        url = faker.uri()

        service = service_crud.get_from_name(name)

        if not service:
            service = service_crud.add(
                name=name,
                artifactory_url=f"{url}/artifactory_example.tar.gz",
                version=faker.word()[:6],
                input_form=make_service_input_form(),
                owner_team_name=astro_team_in_db.name,
                platform=platform,
                service_category=service_category,
                tool=tool,
                pipeline=faker.word(),
                stage=service_stage,
            )
            services.append(service)
    service_crud.commit()

    yield services

    for service in services:
        service_crud.delete(service)
    service_crud.commit()


@fixture
def service_form_from_db(faker, service_in_db) -> List[Dict[str, Any]]:
    yield [
        {
            "service_reference": f"{service_in_db.name}_{faker.random_int()}",
            "service_id": service_in_db.id,
            "input": {"name": faker.word(), "quantity": faker.random_int(), "country": faker.country()},
        }
    ]
