"""
Module for Plan related test fixtures
"""

from pytest import fixture

from ei.cmpe.cmpe_api.orm.crud import PlanCRUD
from ei.cmpe.cmpe_api.orm.models import Plan


@fixture
def plan(faker, project) -> Plan:
    yield Plan(project_id=project.id)


@fixture
def plan_crud(session) -> PlanCRUD:
    yield PlanCRUD(session)


@fixture
def plan_in_db(faker, session, project_in_db, plan_crud) -> Plan:
    plan = plan_crud.add(project_id=project_in_db.id)
    session.commit()

    yield plan

    plan_crud.delete(plan)
    session.commit()
