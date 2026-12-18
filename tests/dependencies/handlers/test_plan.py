"""
Test module for PlanHandler related dependencies
"""

from ei.cmpe.cmpe_api.dependencies.handlers import get_plan_handler
from ei.cmpe.cmpe_api.handlers import PlanHandler


def test_get_plan_handler(session, project_handler, service_handler):
    plan_handler_getter = get_plan_handler(
        session=session, project_handler=project_handler, service_handler=service_handler
    )
    assert isinstance(next(plan_handler_getter), PlanHandler)
