"""
Module for RunHandler related fixtures
"""

from pytest import fixture

from ei.cmpe.cmpe_api.handlers.run import BaseRunHandler, RunHandler


@fixture
def base_run_handler(session, artifact_archive_handler) -> BaseRunHandler:
    yield BaseRunHandler(session=session, artifact_archive_handler=artifact_archive_handler)


@fixture
def run_handler(session, artifact_handler, artifact_archive_handler, terraform_handler):
    yield RunHandler(
        session=session,
        artifact_handler=artifact_handler,
        artifact_archive_handler=artifact_archive_handler,
        terraform_handler=terraform_handler,
    )
