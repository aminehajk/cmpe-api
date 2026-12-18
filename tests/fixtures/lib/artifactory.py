"""
Module for the definitions of ArtifactoryConnector related fixtures
"""

from pytest import fixture

from ei.cmpe.cmpe_api.lib import ArtifactoryConnector


@fixture
def artifactory_connector(clear_get_settings_cache, init_env_file) -> ArtifactoryConnector:
    yield ArtifactoryConnector()


@fixture
def mock_artifactory_connector_get_archive(mocker, archive_bytes):
    def side_effect(
        path,
        stage,
        package_name,
        package_version,
        pipeline,
    ):
        archive_bytes.seek(0)
        return archive_bytes

    func = mocker.patch(
        "ei.cmpe.cmpe_api.lib.artifactory.connector.ArtifactoryConnector.get_archive", side_effect=side_effect
    )
    yield func


@fixture
def mock_artifactory_connector_ping(mocker):
    func = mocker.patch("ei.cmpe.cmpe_api.lib.artifactory.connector.ArtifactoryConnector.ping", return_value=True)
    yield func


@fixture
def mock_artifactory_connector_upload_archive(faker, mocker):
    func = mocker.patch("ei.cmpe.cmpe_api.lib.artifactory.connector.ArtifactoryConnector.upload_archive")
    yield func
