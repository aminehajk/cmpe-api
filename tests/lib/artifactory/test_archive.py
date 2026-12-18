"""
Test module of ArtifactoryArchiveBuilder
"""

import tarfile

from pytest import fail

from ei.cmpe.cmpe_api.lib.artifactory.archive import ArtifactoryArchiveBuilder


class TestArtifactoryArchiveBuilder:
    def test_build_archive(self, faker, hcl_dir):
        archive_name = faker.word()
        archive = ArtifactoryArchiveBuilder.build_archive(archive_name, hcl_dir)

        with tarfile.open(archive.name) as tar:
            files = {tar_info.name: tar_info.size for tar_info in tar}

        assert "main.tf" in files
        assert files["main.tf"] > 0
        assert "providers.tf" in files
        assert files["providers.tf"] > 0
        assert "variables.tf" in files
        assert files["variables.tf"] > 0

    def test_create_tar_info(self, faker):
        content = faker.word()
        file_name = faker.file_name(extension="tf")

        data, tar_info = ArtifactoryArchiveBuilder._create_tar_info(file_name, content)
        assert data.read().decode() == content
        assert tar_info.name == file_name

    def test_get_example_files_from_archive_1(self, faker, archive_path_1):
        """
        This test handle an archive which contains a "providers.tf" file
        """
        try:
            file_2_content = ArtifactoryArchiveBuilder.get_example_files_from_archive(archive_path_1)
        except Exception as e:
            fail(f"Unexpected exception : {e}")

        assert "main.tf" in file_2_content
        assert file_2_content["main.tf"] is not None
        assert "provider.tf" not in file_2_content
        assert "providers.tf" in file_2_content
        assert file_2_content["providers.tf"] is not None
        assert "variables.tf" in file_2_content
        assert file_2_content["variables.tf"] is not None

    def test_get_example_files_from_archive_2(self, faker, archive_path_2):
        """
        This test handle an archive which contains a "provider.tf" file
        """
        try:
            file_2_content = ArtifactoryArchiveBuilder.get_example_files_from_archive(archive_path_2)
        except Exception as e:
            fail(f"Unexpected exception : {e}")

        assert "main.tf" in file_2_content
        assert file_2_content["main.tf"] is not None
        assert "provider.tf" in file_2_content
        assert file_2_content["provider.tf"] is not None
        assert "providers.tf" not in file_2_content
        assert "variables.tf" in file_2_content
        assert file_2_content["variables.tf"] is not None

    def test_get_example_files_from_archive_3(self, faker, archive_path_3):
        """
        This test handle a .zip archive which contains a "providers.tf" file
        """
        try:
            file_2_content = ArtifactoryArchiveBuilder.get_example_files_from_archive(archive_path_3)
        except Exception as e:
            fail(f"Unexpected exception : {e}")

        assert "main.tf" in file_2_content
        assert file_2_content["main.tf"] is not None
        assert "provider.tf" not in file_2_content
        assert "providers.tf" in file_2_content
        assert file_2_content["providers.tf"] is not None
        assert "variables.tf" in file_2_content
        assert file_2_content["variables.tf"] is not None
