"""
Test module for RunHandler related dependencies
"""

from ei.cmpe.cmpe_api.dependencies.handlers import get_base_run_handler, get_run_handler
from ei.cmpe.cmpe_api.handlers import BaseRunHandler, RunHandler


def test_get_base_run_handler(session, artifact_archive_handler):
    base_run_handler_getter = get_base_run_handler(session=session, artifact_archive_handler=artifact_archive_handler)
    assert isinstance(next(base_run_handler_getter), BaseRunHandler)


def test_get_run_handler(session, artifact_handler, artifact_archive_handler, terraform_handler):
    run_handler_getter = get_run_handler(
        session=session,
        artifact_handler=artifact_handler,
        artifact_archive_handler=artifact_archive_handler,
        terraform_handler=terraform_handler,
    )
    assert isinstance(next(run_handler_getter), RunHandler)
