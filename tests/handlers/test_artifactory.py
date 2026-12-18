"""
Test module of Artifactory Handler
"""

import random
import re

from ei.cmpe.cmpe_api.handlers.artifactory import ArtifactoryHandler
from ei.cmpe.cmpe_api.static import REPO_PIPELINE


class TestArtifactoryHandler:
    def test_init(self, artifactory_connector):
        artifactory_handler = ArtifactoryHandler(artifactory_connector)
        assert artifactory_handler.artifactory_connector == artifactory_connector

    def test_get_archive(self, faker, mock_artifactory_connector_get_archive, artifactory_handler, service_stage):
        artifactory_url = (
            "https://repo.cm-cic.fr/artifactory/internal-terraform-prd/projects/cmpe/r-cmpe-cmpe-rhel85_1.1_.tar.gz"
        )
        path = result = re.search(r"/internal-terraform-(prd|dev|sit|uat)/(.+)", artifactory_url).group(2)
        stage = service_stage.value.lower()
        package_name = faker.word()
        package_version = faker.word()
        expected = mock_artifactory_connector_get_archive.side_effect(
            path=path, stage=stage, package_name=package_name, package_version=package_version, pipeline=REPO_PIPELINE
        )
        result = artifactory_handler.get_archive(
            artifactory_url=artifactory_url, stage=stage, package_name=package_name, package_version=package_version
        )
        assert result == expected
        assert mock_artifactory_connector_get_archive.call_count == 1

    def test_post_archive(self, faker, mock_artifactory_connector_upload_archive, artifactory_handler, stage):
        artifactory_handler.post_archive(faker.uri(), stage, faker.word(), faker.word())
        assert mock_artifactory_connector_upload_archive.call_count == 1

    def test_save_archive(self, faker, archive_bytes, artifactory_handler):
        file_name = faker.file_name(extension="")
        suffix = random.choice([".tar.gz", ".zip"])

        archive_path = artifactory_handler.save_archive(archive_bytes, file_name, suffix)

        assert archive_path.suffixes in [[".tar", ".gz"], [".zip"]]
        assert archive_path.name.startswith(file_name)
