"""
Definition the CRUD class for the model ArtifactArchive
"""

from collections.abc import Sequence

from fastapi_pagination import Page
from fastapi_pagination.ext.sqlalchemy import paginate
from sqlalchemy import asc, select

from ei.cmpe.cmpe_api.lib import CustomParams
from ei.cmpe.cmpe_api.orm.crud.generic import CRUD
from ei.cmpe.cmpe_api.orm.models import ArtifactArchive
from ei.cmpe.cmpe_api.orm.types import RegionStageEnum


class ArtifactArchiveCRUD(CRUD[ArtifactArchive]):
    def add(
        self,
        artifact_id: int,
        artifactory_url: str | None = None,
        input_request: dict | None = None,
        stage: RegionStageEnum | None = None,
    ) -> ArtifactArchive:
        """
        Create and add an entity ArtifactArchive to the session / database
        Need to be committed afterward
        :param artifact_id: id of the artifact
        :param artifactory_url: url to the repository of the archive (stored or to store)
        :param input_request: stages variables with the various variables to use on a specific stage
        :return: the entity Artifact created
        """
        artifact_archive = ArtifactArchive(
            artifact_id=artifact_id, artifactory_url=artifactory_url, input_request=input_request, stage=stage
        )
        self.session.add(artifact_archive)
        return artifact_archive

    def fetch(self, artifact_id: int | None, params: CustomParams | None = None) -> Page | Sequence[ArtifactArchive]:
        """
        Fetch a list of entities Artifact Archives of an artifact from the database
        :param artifact_id: ID of the artifact to filter archives by.
        :param params: Pagination parameters (optional).
        :return: a list of entities ArtifactArchive
        """
        query = select(ArtifactArchive).order_by(asc(ArtifactArchive.id))
        # Filter by artifact_id if provided
        if artifact_id:
            query = query.where(ArtifactArchive.artifact_id == artifact_id)
        if params and params.size is not None:
            return paginate(self.session, query, params)
        stmt = self.session.scalars(query)
        return stmt.all()

    def get(self, artifact_archive_id: int) -> ArtifactArchive | None:
        """
        Get one entity ArtifactArchive, or none, from the database
        :param artifact_archive_id: id of the artifact_archive
        :return: the entity ArtifactArchive found, None otherwise
        """
        query = select(ArtifactArchive)
        query = self._add_filters(query, id=artifact_archive_id)
        stmt = self.session.scalars(query)
        return stmt.one_or_none()
