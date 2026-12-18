"""
Test module for ServiceHandler related dependencies
"""

from ei.cmpe.cmpe_api.dependencies.handlers.service import get_service_handler
from ei.cmpe.cmpe_api.handlers import ServiceHandler


def test_get_service_handler(session, artifactory_handler):
    service_handler_getter = get_service_handler(session=session, artifactory_handler=artifactory_handler)
    assert isinstance(next(service_handler_getter), ServiceHandler)
