"""
Test module of Run
"""

from ei.cmpe.cmpe_api.orm.models import Run


class TestRun:
    def test_init(self, faker, artifact_archive, make_persoid):
        artifact_archive_id = artifact_archive.id
        applicant = make_persoid()
        last_run_date = faker.date_time()
        status = faker.word()

        run = Run(
            artifact_archive_id=artifact_archive_id,
            status=status,
            applicant=applicant,
            last_run_date=last_run_date,
        )

        assert run.artifact_archive_id == artifact_archive_id
        assert run.status == status
        assert run.applicant == applicant
        assert run.last_run_date == last_run_date

    def test_repr(self, run):
        run_str = run.__repr__()
        assert run_str == (
            "<Run("
            f"id={run.id}, "
            f"artifact_archive_id={run.artifact_archive_id}, "
            f"status={run.status}, "
            f"applicant={run.applicant}, "
            f"last_run_date={run.last_run_date}, "
            f"workspace_id={run.workspace_id}, "
            f"workspace_name={run.workspace_name}, "
            f"terraform_run_id={run.terraform_run_id}, "
            f"stage={run.stage}, "
            f"run_type={run.run_type}, "
            f"added_at={run.added_at}, "
            f"updated_at={run.updated_at}"
            ")>"
        )
