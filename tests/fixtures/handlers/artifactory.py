"""
Module of test fixtures related to ArtifactoryHandler class
"""

from pytest import fixture

from ei.cmpe.cmpe_api.handlers import ArtifactoryHandler


@fixture
def artifactory_handler(artifactory_connector):
    yield ArtifactoryHandler(artifactory_connector=artifactory_connector)


@fixture
def mock_artifactory_handler_get_archive(mocker, archive_bytes):
    def side_effect(artifactory_url, stage, package_name, package_version, pipeline=None):
        archive_bytes.seek(0)
        return archive_bytes

    func = mocker.patch("ei.cmpe.cmpe_api.handlers.artifactory.ArtifactoryHandler.get_archive", side_effect=side_effect)
    yield func


@fixture
def mock_artifactory_handler_post_archive(faker, mocker):
    func = mocker.patch(
        "ei.cmpe.cmpe_api.handlers.artifactory.ArtifactoryHandler.post_archive", return_value=faker.uri()
    )
    yield func
