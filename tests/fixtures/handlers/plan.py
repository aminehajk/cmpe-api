"""
Module of test fixtures related to PlanHandler class
"""

from pytest import fixture

from ei.cmpe.cmpe_api.handlers.plan import BasePlanHandler, PlanHandler


@fixture
def base_plan_handler(session, project_handler, service_handler) -> BasePlanHandler:
    yield BasePlanHandler(session=session, project_handler=project_handler, service_handler=service_handler)


@fixture
def plan_handler(session, project_handler, service_handler) -> PlanHandler:
    yield PlanHandler(session=session, project_handler=project_handler, service_handler=service_handler)
