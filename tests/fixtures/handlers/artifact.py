"""
Module of test fixtures related to ArtifactHandler class
"""

from pytest import fixture

from ei.cmpe.cmpe_api.handlers.artifact import ArtifactHandler, BaseArtifactHandler


@fixture
def artifact_handler(session, artifactory_handler, plan_handler, artifact_archive_handler) -> ArtifactHandler:
    yield ArtifactHandler(
        session=session,
        artifactory_handler=artifactory_handler,
        plan_handler=plan_handler,
        artifact_archive_handler=artifact_archive_handler,
    )


@fixture
def base_artifact_handler(session, artifactory_handler, plan_handler, artifact_archive_handler) -> BaseArtifactHandler:
    yield BaseArtifactHandler(
        session=session,
        artifactory_handler=artifactory_handler,
        plan_handler=plan_handler,
        artifact_archive_handler=artifact_archive_handler,
    )


@fixture
def mock_can_deploy_to_prod(mocker):
    mock = mocker.patch("ei.cmpe.cmpe_api.handlers.artifact.ArtifactHandler.can_deploy_to_prod")
    mock.return_value = None
    return mock


@fixture
def mock_push_archive(mocker, artifact_with_artifactory_url):
    mock = mocker.patch("ei.cmpe.cmpe_api.handlers.artifact.ArtifactHandler.push_archive")
    mock.return_value = artifact_with_artifactory_url
    return mock
