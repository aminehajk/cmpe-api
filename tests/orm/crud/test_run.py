"""
Test module of RunCRUD
"""


class TestRunCRUD:
    def test_add(self, session, faker, artifact_archive_in_db, make_persoid, run_crud):
        artifact_archive_id = artifact_archive_in_db.id
        status = faker.word()
        applicant = make_persoid()
        last_run_date = faker.date_time()

        run = run_crud.add(
            artifact_archive_id=artifact_archive_id, status=status, applicant=applicant, last_run_date=last_run_date
        )
        assert run in session
        assert run.artifact_archive_id == artifact_archive_id
        assert run.status == status
        assert run.applicant == applicant
        assert run.last_run_date == last_run_date

    def test_delete(self, run_in_db, run_crud):
        run_crud.delete(run_in_db)
        run_crud.commit()
        run = run_crud.get(run_id=run_in_db.id)
        assert run is None

    def test_fetch(self, run_in_db, run_crud):
        artifact_archive = run_in_db.artifact_archive
        artifact_id = artifact_archive.artifact_id
        runs = run_crud.fetch(artifact_id=artifact_id)
        assert runs
        assert len(runs) > 0
        assert run_in_db in runs

    def test_get(self, run_in_db, run_crud):
        run = run_crud.get(run_id=run_in_db.id)
        assert run
        assert run.artifact_archive_id == run_in_db.artifact_archive_id
        assert run.status == run_in_db.status
        assert run.applicant == run_in_db.applicant
        assert run.last_run_date == run_in_db.last_run_date
        assert run.added_at is not None
        assert run.updated_at is not None
