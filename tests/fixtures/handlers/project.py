"""
Module of test fixtures related to ProjectHandler class
"""

from pytest import fixture

from ei.cmpe.cmpe_api.handlers.project import BaseProjectHandler, ProjectHandler


@fixture
def base_project_handler(session) -> BaseProjectHandler:
    yield BaseProjectHandler(session)


@fixture
def project_handler(session) -> ProjectHandler:
    yield ProjectHandler(session)
