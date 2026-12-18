"""
Test module for Artifact related dependencies
"""

from ei.cmpe.cmpe_api.dependencies.handlers import get_artifact_handler
from ei.cmpe.cmpe_api.handlers import ArtifactHandler


def test_get_artifact_handler(session, artifactory_handler, artifact_archive_handler, plan_handler):
    artifact_handler_getter = get_artifact_handler(
        session=session,
        artifactory_handler=artifactory_handler,
        artifact_archive_handler=artifact_archive_handler,
        plan_handler=plan_handler,
    )
    assert isinstance(next(artifact_handler_getter), ArtifactHandler)
