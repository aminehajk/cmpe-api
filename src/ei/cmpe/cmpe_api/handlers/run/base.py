"""
Module for the definition of a basic RunHandler. It is only and mainly used
for database operations.

For more check run.py, below.
"""

from collections.abc import Sequence
from datetime import datetime

from fastapi_pagination import Page
from sqlalchemy.orm import Session

from ei.cmpe.cmpe_api.handlers.artifact_archive import ArtifactArchiveHandler
from ei.cmpe.cmpe_api.handlers.generic import DatabaseHandler
from ei.cmpe.cmpe_api.lib import CustomParams
from ei.cmpe.cmpe_api.orm.crud import RunCRUD
from ei.cmpe.cmpe_api.orm.models import Run
from ei.cmpe.cmpe_api.schemas import RunWrite
from ei.cmpe.cmpe_api.static import RUN_NOT_FOUND


class BaseRunHandler(DatabaseHandler):
    def __init__(self, session: Session, artifact_archive_handler: ArtifactArchiveHandler):
        super().__init__(session)
        # Crud used throughout the handler
        self.crud = RunCRUD(self.session)
        self.artifact_archive_handler = artifact_archive_handler

    def create_in_db(self, payload: RunWrite) -> Run:  # type: ignore[override]
        """
        Add a run into the database
        :param payload: Pydantic schema representing a run
        :raises HTTPException: with 404 code if the artifact does not exist
        :raises HTTPException: with 404 code if the plan does not exist
        :raises HTTPException: with 404 code if the project does not exists
        :return: the run created
        """
        # Check Artifact
        _ = self.artifact_archive_handler.get_in_db(payload.artifact_archive_id)

        run = self.crud.add(
            artifact_archive_id=payload.artifact_archive_id,
            applicant=payload.applicant,
            last_run_date=datetime.now(),
            status=payload.status,
            workspace_id=payload.workspace_id,
            workspace_name=payload.workspace_name,
            terraform_run_id=payload.terraform_run_id,
            stage=payload.stage,
            run_type=payload.run_type,
        )
        self.session.commit()
        return run

    def delete_in_db(self, run_id: int) -> None:
        """
        Delete a run from the database
        :param run_id: id of the run to delete
        :raises HTTPException: with 404 code if run not found
        """
        run = self.get_in_db(run_id)
        self.crud.delete(run)
        self.crud.commit()

    def fetch_in_db(
        self,
        artifact_id: int,
        status_str: str | None = None,
        applicant: str | None = None,
        params: CustomParams | None = None,
    ) -> Page | Sequence[Run]:
        """
        Get runs from the database
        :param artifact_id: id of the artifact
        :param status_str: status of the run to filter on
        :param applicant: applicant of the run to filter on
        :return: list of runs
        """
        return self.crud.fetch(artifact_id=artifact_id, status=status_str, applicant=applicant, params=params)

    def get_in_db(self, run_id: int) -> Run:
        """
        Get one run from the database
        :param run_id: id of the run to get
        :raises HTTPException: with 404 if no run is found
        :return: the run found
        """
        run = self.crud.get(run_id)
        self.raise_not_found(entity=run, message=RUN_NOT_FOUND)
        return run  # type: ignore[return-value]
