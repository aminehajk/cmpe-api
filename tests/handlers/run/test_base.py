"""
Test module of BaseRunHandler
"""

from fastapi import HTTPException
from pytest import raises

from ei.cmpe.cmpe_api.handlers import ArtifactArchiveHandler, BaseRunHandler
from ei.cmpe.cmpe_api.orm.crud import RunCRUD
from ei.cmpe.cmpe_api.schemas import RunWrite


class TestBaseRunHandler:
    def test_init(self, session, artifact_archive_handler):
        run_handler = BaseRunHandler(session, artifact_archive_handler)
        assert run_handler
        assert isinstance(run_handler.crud, RunCRUD)
        assert isinstance(run_handler.artifact_archive_handler, ArtifactArchiveHandler)

    def test_create_in_db(self, faker, artifact_archive_in_db, make_persoid, base_run_handler):
        artifact_archive_id = artifact_archive_in_db.id
        applicant = make_persoid()
        status = faker.word()

        run = base_run_handler.create_in_db(
            payload=RunWrite(artifact_archive_id=artifact_archive_id, applicant=applicant, status=status)
        )

        assert run.artifact_archive_id == artifact_archive_id
        assert run.applicant == applicant
        assert run.status == status
        assert run.last_run_date is not None

    def test_create_in_db_artifact_not_found(self, faker, make_persoid, base_run_handler):
        artifact_archive_id = faker.random_int()
        applicant = make_persoid()
        status = faker.word()

        payload = RunWrite(artifact_archive_id=artifact_archive_id, applicant=applicant, status=status)

        with raises(HTTPException):
            base_run_handler.create_in_db(payload)

    def test_delete_in_db(self, run_in_db, run_crud, base_run_handler):
        base_run_handler.delete_in_db(run_in_db.id)
        assert not run_crud.get(run_in_db.id)

    def test_delete_in_db_not_found(self, faker, base_run_handler):
        run_id = faker.random_int()
        with raises(HTTPException):
            base_run_handler.delete_in_db(run_id)

    def test_fetch_in_db(self, artifact_in_db, run_in_db, base_run_handler):
        artifact_id = artifact_in_db.id
        runs = base_run_handler.fetch_in_db(artifact_id=artifact_id)
        assert runs
        assert len(runs) > 0
        assert run_in_db in runs

    def test_fetch_in_db_applicant(self, artifact_in_db, run_in_db, base_run_handler):
        artifact_id = artifact_in_db.id
        runs = base_run_handler.fetch_in_db(artifact_id=artifact_id, applicant=run_in_db.applicant)
        assert runs
        assert len(runs) > 0
        assert run_in_db in runs

    def test_fetch_in_db_empty(self, faker, base_run_handler):
        artifact_id = faker.random_int()
        runs = base_run_handler.fetch_in_db(artifact_id=artifact_id)
        assert not runs

    def test_get_in_db(self, run_in_db, base_run_handler):
        run = base_run_handler.get_in_db(run_in_db.id)
        assert run.id == run_in_db.id
        assert run.artifact_archive_id == run_in_db.artifact_archive_id
        assert run.applicant == run_in_db.applicant
        assert run.status == run_in_db.status

    def test_get_in_db_not_found(self, faker, base_run_handler):
        run_id = faker.random_int()
        with raises(HTTPException):
            base_run_handler.get_in_db(run_id)
