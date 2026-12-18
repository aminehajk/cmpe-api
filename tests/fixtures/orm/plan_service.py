"""
Module for PlanService related test fixtures
"""

from typing import List

from pytest import fixture

from ei.cmpe.cmpe_api.orm.crud import PlanServiceCRUD
from ei.cmpe.cmpe_api.orm.models import PlanService


@fixture
def plan_service(faker, plan, service) -> PlanService:
    yield PlanService(plan_id=plan.id, service_id=service.id, count=faker.random_int(max=5))


@fixture
def plan_service_crud(session) -> PlanServiceCRUD:
    yield PlanServiceCRUD(session)


@fixture
def plan_service_in_db(faker, plan_in_db, service_in_db, plan_service_crud) -> PlanService:
    plan_service = plan_service_crud.add(
        plan_id=plan_in_db.id, service_id=service_in_db.id, count=faker.random_int(max=5)
    )
    plan_service_crud.commit()

    yield plan_service

    plan_service_crud.delete(plan_service)
    plan_service_crud.commit()


@fixture
def plan_services_in_db(request, faker, plan_in_db, services_in_db, plan_service_crud) -> List[PlanService]:
    n = request.param

    plan_id = plan_in_db.id

    inserted_service_ids: set = set()
    plan_services = []
    for _ in range(n):
        service = faker.random_element(services_in_db)
        service_id = service.id
        if service_id in inserted_service_ids:
            continue
        count = faker.random_int(max=5)

        plan_service = plan_service_crud.get(plan_id=plan_id, service_id=service_id)

        if not plan_service:
            plan_service = plan_service_crud.add(plan_id=plan_id, service_id=service_id, count=count)
            plan_services.append(plan_service)
            inserted_service_ids.add(service_id)
    plan_service_crud.commit()

    yield plan_services

    for plan_service in plan_services:
        plan_service_crud.delete(plan_service)
    plan_service_crud.commit()
