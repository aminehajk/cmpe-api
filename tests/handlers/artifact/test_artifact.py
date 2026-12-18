"""
Test module of ArtifactHandler
"""

from fastapi import HTTPException
from pytest import raises

from ei.cmpe.cmpe_api.handlers import ArtifactArchiveHandler, ArtifactoryHandler, PlanHandler, ProjectHandler
from ei.cmpe.cmpe_api.handlers.artifact import ArtifactHandler
from ei.cmpe.cmpe_api.orm.crud import ArtifactCRUD


class TestArtifactHandler:
    def test_init(self, session, artifactory_handler, plan_handler, artifact_archive_handler):
        artifact_handler = ArtifactHandler(
            session=session,
            artifactory_handler=artifactory_handler,
            artifact_archive_handler=artifact_archive_handler,
            plan_handler=plan_handler,
        )
        assert artifact_handler
        assert isinstance(artifact_handler.crud, ArtifactCRUD)
        assert isinstance(artifact_handler.artifactory_handler, ArtifactoryHandler)
        assert isinstance(artifact_handler.artifact_archive_handler, ArtifactArchiveHandler)
        assert isinstance(artifact_handler.plan_handler, PlanHandler)
        assert isinstance(artifact_handler.project_handler, ProjectHandler)

    def test_delete_by_user(self, artifact_in_db, artifact_handler, artifact_crud, user):
        artifact_id = artifact_in_db.id
        artifact_handler.delete_by_user(artifact_id=artifact_id, user=user)
        assert artifact_crud.get(artifact_id=artifact_in_db.id) is None

    def test_delete_by_user_forbidden(self, faker, artifact_in_db, artifact_handler, user):
        user.teams = [faker.bothify("#?##"), faker.bothify("#?##")]

        artifact_id = artifact_in_db.id

        with raises(HTTPException):
            artifact_handler.delete_by_user(artifact_id=artifact_id, user=user)

    def test_delete_by_user_not_found(self, faker, artifact_handler, user):
        artifact_id = faker.random_int()

        with raises(HTTPException):
            artifact_handler.delete_by_user(artifact_id=artifact_id, user=user)

    def test_get_by_user(self, artifact_in_db, artifact_handler, user):
        artifact_id = artifact_in_db.id

        artifact = artifact_handler.get_by_user(artifact_id=artifact_id, user=user)
        assert artifact == artifact_in_db

    def test_get_by_user_forbidden(self, faker, artifact_in_db, artifact_handler, user):
        user.teams = [faker.bothify("#?##"), faker.bothify("#?##")]

        artifact_id = artifact_in_db.id

        with raises(HTTPException):
            artifact_handler.get_by_user(artifact_id=artifact_id, user=user)

    def test_get_by_user_not_found(self, faker, artifact_handler, user):
        artifact_id = faker.random_int()

        with raises(HTTPException):
            artifact_handler.get_by_user(artifact_id=artifact_id, user=user)
