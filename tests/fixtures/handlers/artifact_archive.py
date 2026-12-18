"""
Module of test fixtures related to ArtifactArchiveHandler class
"""

from pytest import fixture

from ei.cmpe.cmpe_api.handlers.artifact_archive import ArtifactArchiveHandler, BaseArtifactArchiveHandler


@fixture
def artifact_archive_handler(session, artifactory_handler) -> ArtifactArchiveHandler:
    yield ArtifactArchiveHandler(session=session, artifactory_handler=artifactory_handler)


@fixture
def base_artifact_archive_handler(session, artifactory_handler) -> BaseArtifactArchiveHandler:
    yield BaseArtifactArchiveHandler(session=session, artifactory_handler=artifactory_handler)


@fixture
def mock_artifact_archive_handler_download(faker, mocker):
    func = mocker.patch(
        "ei.cmpe.cmpe_api.handlers.artifact_archive.ArtifactArchiveHandler.download", return_value=faker.file_path()
    )
    yield func


@fixture
def mock_add_archive_tfvars(faker, mocker):
    func = mocker.patch(
        "ei.cmpe.cmpe_api.handlers.artifact_archive.ArtifactArchiveHandler.add_archive_tfvars",
        return_value=faker.file_path(),
    )
    yield func


@fixture
def mock_rename_archive_tfvars_file(faker, mocker):
    func = mocker.patch(
        "ei.cmpe.cmpe_api.handlers.artifact_archive.ArtifactArchiveHandler.rename_archive_tfvars_file",
        return_value=faker.file_path(),
    )
    yield func
