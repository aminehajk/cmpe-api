"""
Definition the CRUD class for the model Artifact
"""

from collections.abc import Sequence

from fastapi_pagination import Page
from fastapi_pagination.ext.sqlalchemy import paginate
from sqlalchemy import asc, select

from ei.cmpe.cmpe_api.lib import CustomParams
from ei.cmpe.cmpe_api.orm.crud.generic import CRUD
from ei.cmpe.cmpe_api.orm.models import Artifact


class ArtifactCRUD(CRUD[Artifact]):
    def add(self, plan_id: int, directory_path: str | None = None) -> Artifact:
        """
        Create and add an entity Artifact to the session / database
        Need to be committed afterward
        :param plan_id: id of the plan
        :param directory_path: path to the directory of the artifact
        :return: the entity Artifact created
        """
        artifact = Artifact(plan_id=plan_id, directory_path=directory_path)
        self.session.add(artifact)
        return artifact

    def fetch(self, plan_id: int | None = None, params: CustomParams | None = None) -> Page | Sequence[Artifact]:
        """
        If plan_id
            Fetch a list of entities Artifact of a plan from the database
        else
            Fetch a list of entities Artifact from the database
        :param plan_id: ID of the plan to filter artifacts by (optional).
        :param params: Pagination parameters (optional).
        :return: a list of entities Artifact
        """
        query = select(Artifact).order_by(asc(Artifact.id))
        # Filter by plan_id if provided
        if plan_id:
            query = query.where(Artifact.plan_id == plan_id)
        if params and params.size is not None:
            return paginate(self.session, query, params)
        stmt = self.session.scalars(query)
        return stmt.all()

    def get(self, artifact_id: int) -> Artifact | None:
        """
        Get one entity Artifact, or none, from the database
        :param artifact_id: id of the artifact
        :return: the entity Artifact found, None otherwise
        """
        query = select(Artifact)
        query = self._add_filters(query, id=artifact_id)
        stmt = self.session.scalars(query)
        return stmt.one_or_none()
