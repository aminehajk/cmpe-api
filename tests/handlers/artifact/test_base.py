"""
Test module of BaseArtifactHandler
"""

import glob
import tarfile
from pathlib import Path

from fastapi import HTTPException
from pytest import fixture, mark, raises

from ei.cmpe.cmpe_api.handlers import ArtifactArchiveHandler, ArtifactoryHandler, PlanHandler
from ei.cmpe.cmpe_api.handlers.artifact import BaseArtifactHandler
from ei.cmpe.cmpe_api.orm.crud import ArtifactCRUD
from ei.cmpe.cmpe_api.schemas import ArtifactWrite
from ei.cmpe.cmpe_api.orm.types import RegionStageEnum


class TestBaseArtifactHandler:
    def test_init(self, session, artifactory_handler, plan_handler, artifact_archive_handler):
        base_artifact_handler = BaseArtifactHandler(
            session=session,
            artifactory_handler=artifactory_handler,
            plan_handler=plan_handler,
            artifact_archive_handler=artifact_archive_handler,
        )
        assert base_artifact_handler
        assert isinstance(base_artifact_handler.crud, ArtifactCRUD)
        assert isinstance(base_artifact_handler.artifactory_handler, ArtifactoryHandler)
        assert isinstance(base_artifact_handler.plan_handler, PlanHandler)
        assert isinstance(base_artifact_handler.artifact_archive_handler, ArtifactArchiveHandler)

    @fixture
    def temp_artifact_base_path(self, temp_directory):
        """Fixture pour créer un chemin temporaire pour les artefacts"""
        yield temp_directory

    def test_create_directory(self, faker, base_artifact_handler, temp_artifact_base_path):
        """Test avec un chemin temporaire existant"""
        # Remplacer le path par défaut pour éviter les problèmes de permission
        import os

        os.environ["ARTIFACT_BASE_PATH"] = temp_artifact_base_path

        directory_name = faker.word()
        directory_path = base_artifact_handler.create_directory(directory_name)
        assert Path(directory_path).exists()

    def test_create_in_db(self, faker, plan_in_db, artifact_crud, base_artifact_handler):
        plan_id = plan_in_db.id
        directory_path = faker.file_path(extension=[])

        artifact = base_artifact_handler.create_in_db(ArtifactWrite(plan_id=plan_id, directory_path=directory_path))

        assert artifact.plan_id == plan_id
        assert artifact.directory_path == directory_path
        assert artifact.added_at is not None
        assert artifact.updated_at is not None

        artifact_crud.delete(artifact)
        artifact_crud.commit()

    def test_create_archive(self, faker, artifact_with_hcl_files, base_artifact_handler):
        temp_dir = base_artifact_handler.create_archive(artifact=artifact_with_hcl_files, archive_name=faker.text())
        assert temp_dir
        with tarfile.open(temp_dir.name, "r:gz") as tar:
            tarinfos = list(tar)
            for tar_info in tarinfos:
                assert tar_info.size > 0

            tarinfo_names = [tar_info.name for tar_info in tarinfos]

            assert "main.tf" in tarinfo_names
            assert "providers.tf" in tarinfo_names
            assert "variables.tf" in tarinfo_names

    def test_create_hcl_files(
        self,
        faker,
        plan_in_db,
        stage,
        plan_service_in_db,
        mock_artifactory_handler_get_archive,
        artifact_crud,
        base_artifact_handler,
        init_artifact_path_env_var,
    ):
        plan_id = plan_in_db.id

        artifact = base_artifact_handler.create_hcl_files(plan_id=plan_id)
        assert artifact
        assert artifact.directory_path
        assert not artifact.validated

        file_paths = glob.glob(artifact.directory_path + "/*")
        files = [Path(file).name for file in file_paths]
        assert "main.tf" in files
        assert "providers.tf" in files
        assert "variables.tf" in files

        artifact_crud.delete(artifact)
        artifact_crud.commit()

    @mark.parametrize("services_in_db, plan_services_in_db", [(10, 2)], indirect=True)
    def test_create_hcl_files_multiple_services(
        self,
        faker,
        stage,
        plan_in_db,
        services_in_db,
        plan_services_in_db,
        mock_artifactory_handler_get_archive,
        artifact_crud,
        base_artifact_handler,
        init_artifact_path_env_var,
    ):
        plan_id = plan_in_db.id
        artifact = base_artifact_handler.create_hcl_files(plan_id=plan_id)
        assert artifact
        assert artifact.directory_path
        assert not artifact.validated

        file_paths = glob.glob(artifact.directory_path + "/*")
        files = [Path(file).name for file in file_paths]
        assert "main.tf" in files
        assert "providers.tf" in files
        assert "variables.tf" in files

        artifact_crud.delete(artifact)
        artifact_crud.commit()

    def test_delete_in_db(self, artifact_in_db, artifact_crud, base_artifact_handler):
        artifact_id = artifact_in_db.id
        base_artifact_handler.delete_in_db(artifact_id=artifact_id)
        assert not artifact_crud.get(artifact_id=artifact_id)

    def test_delete_in_db_not_found(self, faker, base_artifact_handler):
        with raises(HTTPException):
            base_artifact_handler.delete_in_db(artifact_id=faker.random_int())

    def test_fetch_in_db(self, artifact_in_db, base_artifact_handler):
        artifacts = base_artifact_handler.fetch_in_db()
        assert artifacts
        assert len(artifacts) > 0
        assert artifact_in_db in artifacts

    def test_fetch_in_db_empty(self, base_artifact_handler):
        plans = base_artifact_handler.fetch_in_db()
        assert not plans

    def test_get_file(self, artifact_with_file, base_artifact_handler):
        file = base_artifact_handler.get_file(artifact_with_file, "terraform.tfvars")
        assert file
        assert file.exists()

    def test_get_form(self, artifact_with_variables, base_artifact_handler):
        form = base_artifact_handler.get_form(artifact_with_variables)
        assert not form

    def test_get_in_db(self, artifact_in_db, base_artifact_handler):
        artifact_id = artifact_in_db.id
        plan_id = artifact_in_db.plan_id
        directory_path = artifact_in_db.directory_path

        artifact = base_artifact_handler.get_in_db(artifact_id=artifact_id)
        assert artifact.id == artifact_id
        assert artifact.plan_id == plan_id
        assert artifact.directory_path == directory_path

    def test_get_in_db_not_found(self, faker, base_artifact_handler):
        artifact_id = faker.random_int()
        with raises(HTTPException):
            base_artifact_handler.get_in_db(artifact_id=artifact_id)

    def test_can_not_deploy_to_prod_(self, faker, base_artifact_handler):
        artifact_id = faker.random_int()
        with raises(HTTPException):
            base_artifact_handler.can_deploy_to_prod(artifact_id=artifact_id)

    def test_can_deploy_to_prod_(
        self,
        faker,
        artifact_in_db,
        artifact_archive_in_db,
        base_artifact_handler,
        run_in_db,
        run_crud,
        artifact_archive_crud,
    ):
        artifact_id = artifact_in_db.id
        artifact_archive_in_db.artifact_id = artifact_in_db.id
        artifact_archive_in_db.stage = RegionStageEnum.LUAT
        artifact_archive_crud.commit()
        run_in_db.artifact_archive_id = artifact_archive_in_db.id
        run_crud.commit()
        base_artifact_handler.can_deploy_to_prod(artifact_id=artifact_id)
