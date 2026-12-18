"""
Test module of BaseArtifactArchiveHandler
"""

import tarfile
from pathlib import Path

from fastapi import HTTPException
from pytest import fail, raises

from ei.cmpe.cmpe_api.handlers import ArtifactoryHandler
from ei.cmpe.cmpe_api.handlers.artifact_archive import BaseArtifactArchiveHandler
from ei.cmpe.cmpe_api.orm.crud import ArtifactArchiveCRUD
from ei.cmpe.cmpe_api.orm.types import RegionStageEnum
from ei.cmpe.cmpe_api.schemas import ArtifactArchiveWrite


class TestBaseArtifactArchiveHandler:
    def test_init(self, session, artifactory_handler):
        base_artifact_archive_handler = BaseArtifactArchiveHandler(
            session=session, artifactory_handler=artifactory_handler
        )
        assert base_artifact_archive_handler
        assert isinstance(base_artifact_archive_handler.crud, ArtifactArchiveCRUD)
        assert isinstance(base_artifact_archive_handler.artifactory_handler, ArtifactoryHandler)

    def test_add_archive_tfvars(
        self, artifact_with_temp_dir, artifact_archive_with_input_request, base_artifact_archive_handler
    ):
        tfvars_file_path = base_artifact_archive_handler.add_archive_tfvars(artifact_archive_with_input_request)
        stage = artifact_archive_with_input_request.stage
        assert Path(tfvars_file_path).exists()
        assert stage.value.lower() in str(tfvars_file_path)

    def test_create_in_db(
        self,
        faker,
        artifact_in_db,
        artifact_archive_crud,
        base_artifact_archive_handler,
        stage,
        make_artifact_input_request,
    ):
        artifact_id = artifact_in_db.id
        input_request = make_artifact_input_request

        artifact_archive = base_artifact_archive_handler.create_in_db(
            ArtifactArchiveWrite(artifact_id=artifact_id, input_request=input_request, stage=stage)
        )

        assert artifact_archive.artifact_id == artifact_id
        assert artifact_archive.input_request == input_request
        assert artifact_archive.added_at is not None
        assert artifact_archive.updated_at is not None

        artifact_archive_crud.delete(artifact_archive)
        artifact_archive_crud.commit()

    def test_create_artifact_archive_object(
        self,
        faker,
        artifact_in_db,
        artifact_archive_crud,
        stage,
        base_artifact_archive_handler,
        make_artifact_input_request,
    ):
        artifact_id = artifact_in_db.id

        artifact_archive = base_artifact_archive_handler.create_artifact_archive_object(
            artifact=artifact_in_db, stage=stage, payload=make_artifact_input_request
        )

        assert artifact_archive.artifact_id == artifact_id
        assert artifact_archive.stage == stage
        assert artifact_archive.added_at is not None
        assert artifact_archive.updated_at is not None

        artifact_archive_crud.delete(artifact_archive)
        artifact_archive_crud.commit()

    def test_delete_in_db(self, artifact_archive_in_db, artifact_archive_crud, base_artifact_archive_handler):
        artifact_archive_id = artifact_archive_in_db.id
        base_artifact_archive_handler.delete_in_db(artifact_archive_id=artifact_archive_id)
        assert not artifact_archive_crud.get(artifact_archive_id=artifact_archive_id)

    def test_delete_in_db_not_found(self, faker, base_artifact_archive_handler):
        with raises(HTTPException):
            base_artifact_archive_handler.delete_in_db(artifact_archive_id=faker.random_int())

    def test_fetch_in_db(self, artifact_archive_in_db, base_artifact_archive_handler):
        artifact_archives = base_artifact_archive_handler.fetch_in_db()
        assert artifact_archives
        assert len(artifact_archives) > 0
        assert artifact_archive_in_db in artifact_archives

    def test_fetch_in_db_empty(self, base_artifact_archive_handler):
        artifact_archives = base_artifact_archive_handler.fetch_in_db()
        assert not artifact_archives

    def test_get_in_db(self, artifact_archive_in_db, base_artifact_archive_handler):
        artifact_archive_id = artifact_archive_in_db.id
        artifact_id = artifact_archive_in_db.artifact_id
        artifactory_url = artifact_archive_in_db.artifactory_url

        artifact_archive = base_artifact_archive_handler.get_in_db(artifact_archive_id=artifact_archive_id)
        assert artifact_archive.id == artifact_archive_id
        assert artifact_archive.artifact_id == artifact_id
        assert artifact_archive.artifactory_url == artifactory_url

    def test_get_in_db_not_found(self, faker, base_artifact_archive_handler):
        artifact_archive_id = faker.random_int()
        with raises(HTTPException):
            base_artifact_archive_handler.get_in_db(artifact_archive_id=artifact_archive_id)

    def test_publish(
        self,
        artifact_archive_in_db,
        mock_artifactory_handler_post_archive,
        base_artifact_archive_handler,
        make_temp_archive,
        faker,
    ):
        version = artifact_archive_in_db.artifact.version
        archive_path = make_temp_archive
        stage = artifact_archive_in_db.stage
        package_version = version
        package_name = faker.word()
        try:
            base_artifact_archive_handler.publish(
                artifact_archive=artifact_archive_in_db,
                archive_path=archive_path,
                package_name=package_name,
                package_version=package_version,
            )
        except Exception as e:
            fail(f"Unexpected exception : {e}")
        mock_artifactory_handler_post_archive.assert_called_with(
            archive_path=archive_path, stage=stage, package_name=package_name, package_version=package_version
        )

    def test_download(
        self,
        artifact_with_artifactory_url,
        mock_artifactory_handler_get_archive,
        base_artifact_archive_handler,
    ):

        archive_path = base_artifact_archive_handler.download(artifact_with_artifactory_url)

        assert archive_path
        mock_artifactory_handler_get_archive.assert_called_once()

    def test_download_artifactoru_url_not_found(
        self,
        artifact_archive_in_db,
        mock_artifactory_handler_get_archive,
        base_artifact_archive_handler,
    ):
        with raises(HTTPException):
            base_artifact_archive_handler.download(artifact_archive_in_db)

    def test_rename_archive_tfvars_file(self, create_tfvars_file, base_artifact_archive_handler, stage):
        file_name = "terraform." + stage.value.lower() + ".tfvars"
        archive_path = create_tfvars_file(file_name)

        new_path = base_artifact_archive_handler.rename_archive_tfvars_file(archive_path=archive_path, stage=stage)

        with tarfile.open(new_path, "r:gz") as tar:
            assert any(member.name == "terraform.auto.tfvars" for member in tar.getmembers()), (
                "The renamed file was not found in the archive"
            )

            assert all(member.name != file_name for member in tar.getmembers()), (
                "The old file still exists in the archive"
            )

    def test_rename_archive_tfvars_file_not_found(self, create_tfvars_file, base_artifact_archive_handler):
        archive_path = create_tfvars_file("unrelated_file.txt")

        with raises(FileNotFoundError, match="terraform.sdev.tfvars not found in the archive."):
            base_artifact_archive_handler.rename_archive_tfvars_file(
                archive_path=archive_path, stage=RegionStageEnum.SDEV
            )

    def test_get_archive_from_stage(
        self,
        artifact_archive_in_db,
        base_artifact_archive_handler,
    ):
        artifact_id = artifact_archive_in_db.artifact_id
        stage = artifact_archive_in_db.stage
        artifact_archive = base_artifact_archive_handler.get_archive_from_stage(artifact_id=artifact_id, stage=stage)
        assert artifact_archive.stage == stage
        assert artifact_archive.artifact_id == artifact_id

    def test_get_archive_from_stage_not_found(self, stage, base_artifact_archive_handler, artifact_in_db):
        artifact_id = artifact_in_db.id

        with raises(HTTPException):
            base_artifact_archive_handler.get_archive_from_stage(artifact_id=artifact_id, stage=stage)
