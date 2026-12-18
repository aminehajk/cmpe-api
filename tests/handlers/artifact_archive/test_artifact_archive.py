"""
Test module of ArtifactHandler
"""

from fastapi import HTTPException
from pytest import raises

from ei.cmpe.cmpe_api.handlers import ArtifactoryHandler, ProjectHandler
from ei.cmpe.cmpe_api.handlers.artifact_archive import ArtifactArchiveHandler
from ei.cmpe.cmpe_api.orm.crud import ArtifactArchiveCRUD


class TestArtifactArchiveHandler:
    def test_init(self, session, artifactory_handler):
        artifact_archive_handler = ArtifactArchiveHandler(session=session, artifactory_handler=artifactory_handler)
        assert artifact_archive_handler
        assert isinstance(artifact_archive_handler.crud, ArtifactArchiveCRUD)
        assert isinstance(artifact_archive_handler.artifactory_handler, ArtifactoryHandler)
        assert isinstance(artifact_archive_handler.project_handler, ProjectHandler)

    def test_delete_by_user(self, artifact_archive_in_db, artifact_archive_handler, artifact_archive_crud, user):
        artifact_archive_id = artifact_archive_in_db.id
        artifact_archive_handler.delete_by_user(artifact_archive_id=artifact_archive_id, user=user)
        assert artifact_archive_crud.get(artifact_archive_id=artifact_archive_in_db.id) is None

    def test_delete_by_user_forbidden(self, faker, artifact_archive_in_db, artifact_archive_handler, user):
        user.teams = [faker.bothify("#?##"), faker.bothify("#?##")]

        artifact_archive_id = artifact_archive_in_db.id

        with raises(HTTPException):
            artifact_archive_handler.delete_by_user(artifact_archive_id=artifact_archive_id, user=user)

    def test_delete_by_user_not_found(self, faker, artifact_archive_handler, user):
        artifact_archive_id = faker.random_int()

        with raises(HTTPException):
            artifact_archive_handler.delete_by_user(artifact_archive_id=artifact_archive_id, user=user)

    def test_get_by_user(self, artifact_archive_in_db, artifact_archive_handler, user):
        artifact_archive_id = artifact_archive_in_db.id

        artifact_archive = artifact_archive_handler.get_by_user(artifact_archive_id=artifact_archive_id, user=user)
        assert artifact_archive == artifact_archive_in_db

    def test_get_by_user_forbidden(self, faker, artifact_archive_in_db, artifact_archive_handler, user):
        user.teams = [faker.bothify("#?##"), faker.bothify("#?##")]

        artifact_archive_id = artifact_archive_in_db.id

        with raises(HTTPException):
            artifact_archive_handler.get_by_user(artifact_archive_id=artifact_archive_id, user=user)

    def test_get_by_user_not_found(self, faker, artifact_archive_handler, user):
        artifact_archive_id = faker.random_int()

        with raises(HTTPException):
            artifact_archive_handler.get_by_user(artifact_archive_id=artifact_archive_id, user=user)
