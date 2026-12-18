"""
Test module for RobinHandler related dependencies
"""

from ei.cmpe.cmpe_api.dependencies.handlers import get_robin_application_handler
from ei.cmpe.cmpe_api.handlers import RobinApplicationHandler


def test_get_robin_application_handler(session):
    robin_application_handler_getter = get_robin_application_handler(session)
    assert isinstance(next(robin_application_handler_getter), RobinApplicationHandler)
