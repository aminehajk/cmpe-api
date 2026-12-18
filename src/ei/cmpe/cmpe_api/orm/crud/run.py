"""
Module of definition of RunCRUD, CRUD class of the Run model
"""

from collections.abc import Sequence
from datetime import datetime

from fastapi_pagination import Page
from fastapi_pagination.ext.sqlalchemy import paginate
from sqlalchemy import asc, select

from ei.cmpe.cmpe_api.lib import CustomParams
from ei.cmpe.cmpe_api.orm.crud.generic import CRUD
from ei.cmpe.cmpe_api.orm.models import Artifact, ArtifactArchive, Run
from ei.cmpe.cmpe_api.orm.types import RegionStageEnum, RunTypeEnum


class RunCRUD(CRUD[Run]):
    def add(
        self,
        artifact_archive_id: int,
        applicant: str,
        last_run_date: datetime,
        status: str | None = None,
        workspace_id: str | None = None,
        workspace_name: str | None = None,
        terraform_run_id: str | None = None,
        stage: RegionStageEnum | None = None,
        run_type: RunTypeEnum | None = None,
    ) -> Run:
        """
        Create and add a run to the session / database
        Need to be committed afterward
        :param artifact_archive_id: id of the artifact archive
        :param status: status of the run
        :param applicant: applicant of the run
        :param last_run_date: date of last run
        :param workspace_id: id of the Terraform workspace
        :param workspace_name: name of the Terraform workspace
        :param terraform_run_id: id of the Terraform run
        :param stage: deployment stage
        :param run_type: type of the run (APPLY or DESTROY)
        :return: the deployment run created
        """
        run = Run(
            artifact_archive_id=artifact_archive_id,
            status=status,
            applicant=applicant,
            last_run_date=last_run_date,
            workspace_id=workspace_id,
            workspace_name=workspace_name,
            terraform_run_id=terraform_run_id,
            stage=stage,
            run_type=run_type,
        )
        self.session.add(run)
        return run

    def fetch(
        self,
        artifact_id: int,
        status: str | None = None,
        applicant: str | None = None,
        params: CustomParams | None = None,
    ) -> Page | Sequence[Run]:
        """
        Fetch a list of runs from the database
        :param artifact_id: id of the artifact to filter on
        :param status: status to filter on
        :param applicant: applicant to filter on
        :return: a list of runs
        """
        query = (
            select(Run)
            .join(ArtifactArchive, Run.artifact_archive_id == ArtifactArchive.id)
            .join(Artifact, ArtifactArchive.artifact_id == Artifact.id)
            .filter(Artifact.id == artifact_id)
            .order_by(asc(Run.id))
        )
        query = self._add_filters(query, status=status, applicant=applicant)
        if params and params.size is not None:
            return paginate(self.session, query, params)
        stmt = self.session.scalars(query)
        return stmt.all()

    def get(self, run_id: int) -> Run | None:
        """
        Get one run, or none, from the database
        :param run_id: id of the run
        :return: the run found, None otherwise
        """
        query = select(Run)
        # Add filters
        query = self._add_filters(query, id=run_id)
        stmt = self.session.scalars(query)
        return stmt.one_or_none()
