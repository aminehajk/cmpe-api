"""
Test module of ArtifactoryConnector
"""

import tarfile
from io import BytesIO
from tempfile import NamedTemporaryFile
from unittest.mock import Mock

from pytest import fixture

from ei.cmpe.cmpe_api.config import get_artifactory_settings
from ei.cmpe.cmpe_api.lib.artifactory import ArtifactoryConnector


class TestArtifactoryConnector:
    @fixture
    def named_temporary_file(self, faker) -> NamedTemporaryFile:
        archive_name = faker.word()
        with NamedTemporaryFile(prefix=archive_name, suffix=".tar.gz", delete=False) as temp_file:
            with tarfile.open(fileobj=temp_file, mode="w:gz") as tar:
                content = faker.sentence()
                content_encoded = content.encode()
                content_bytes = BytesIO(content_encoded)
                # Add file
                tar_info = tarfile.TarInfo(name=faker.file_name(extension="txt"))
                tar_info.size = len(content_encoded)
                tar.addfile(tarinfo=tar_info, fileobj=content_bytes)

            temp_file.flush()
            temp_file.seek(0)

        yield temp_file

    def test_headers(self, artifactory_connector):
        assert artifactory_connector.headers == {
            "app_id": artifactory_connector.app_id,
            "app_key": artifactory_connector.app_key,
            "Authorization": "Basic " + artifactory_connector.api_token,
        }

    def test_init(self, clear_get_settings_cache, init_env_file):
        artifactory_connector = ArtifactoryConnector()
        assert artifactory_connector.root_url == get_artifactory_settings().url

    def test_get_archive(self, faker, mock_requests_get, artifactory_connector, service_stage):
        mock_response = Mock()
        mock_response.content = faker.binary()
        mock_response.status_code = 200

        mock_requests_get.return_value = mock_response
        path = str(faker.url())
        stage = service_stage.value.lower()
        package_name = faker.word()
        package_version = faker.word()
        data = artifactory_connector.get_archive(
            path=path, stage=stage, package_name=package_name, package_version=package_version
        )
        assert data.read() == mock_response.content
        mock_requests_get.assert_called_once()

    def test_ping(self, faker, mock_requests_get, artifactory_connector):
        artifactory_connector.ping()
        mock_requests_get.assert_called_once()

    def test_upload_archive(self, faker, mock_requests_put, archive_path_1, artifactory_connector, stage):
        package_name = faker.word()
        _ = artifactory_connector.upload_archive(
            archive_path=archive_path_1,
            region_stage=stage,
            package_name=package_name,
            package_version=faker.file_name(extension="tar.gz"),
        )

        mock_requests_put.assert_called_once()

    def test_upload_archive_temporary_file(
        self, faker, mock_requests_put, named_temporary_file, artifactory_connector, stage
    ):
        artifactory_connector.upload_archive(
            archive_path=named_temporary_file.name,
            region_stage=stage,
            package_name=faker.word(),
            package_version=faker.word(),
        )

        mock_requests_put.assert_called_once()
