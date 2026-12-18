"""
Test module for ProjectHandler related dependencies
"""

from ei.cmpe.cmpe_api.dependencies.handlers import get_project_handler
from ei.cmpe.cmpe_api.handlers import ProjectHandler


def test_get_project_handler(session):
    project_handler_getter = get_project_handler(session)
    assert isinstance(next(project_handler_getter), ProjectHandler)
