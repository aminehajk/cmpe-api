"""
Module of test fixtures related to ServiceHandler class
"""

from pytest import fixture

from ei.cmpe.cmpe_api.handlers import ServiceHandler


@fixture
def service_handler(session, artifactory_handler) -> ServiceHandler:
    yield ServiceHandler(session, artifactory_handler)
