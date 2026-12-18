"""
Fixture module for Connector
"""

from pytest import fixture

from ei.cmpe.cmpe_api.lib.connector import Connector


@fixture
def connector(faker) -> Connector:
    yield Connector(faker.url())
