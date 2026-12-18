"""
Module for the definition of BaseArtifactHandler

BaseArtifactHandler is used for the processing of user data related to
Artifact, and the creation of the artifact that will be pushed to
Artifactory or Terraform...
"""

from sqlalchemy.orm import Session

from ei.cmpe.cmpe_api.handlers.artifact.base import BaseArtifactHandler
from ei.cmpe.cmpe_api.handlers.artifact_archive.artifact_archive import ArtifactArchiveHandler
from ei.cmpe.cmpe_api.handlers.artifactory import ArtifactoryHandler
from ei.cmpe.cmpe_api.handlers.plan import PlanHandler
from ei.cmpe.cmpe_api.handlers.project import ProjectHandler
from ei.cmpe.cmpe_api.orm.models import Artifact
from ei.cmpe.cmpe_api.schemas import User


class ArtifactHandler(BaseArtifactHandler):
    def __init__(
        self,
        session: Session,
        artifactory_handler: ArtifactoryHandler,
        plan_handler: PlanHandler,
        artifact_archive_handler: ArtifactArchiveHandler,
    ):
        """
        :param session:
        :param artifactory_handler:
        """
        super().__init__(
            session=session,
            artifactory_handler=artifactory_handler,
            plan_handler=plan_handler,
            artifact_archive_handler=artifact_archive_handler,
        )
        # Handler used throughout the handler
        self.project_handler = ProjectHandler(session)

    def delete_by_user(self, artifact_id: int, user: User) -> None:
        """
        Delete artifact by a user
        :param artifact_id: id of the artifact to delete
        :param user: user making the query
        :raises HTTPException: with 404 if no artifact is found
        :raises HTTPException: with 404 if no plan is found
        :raises HTTPException: with 404 if no project is found
        :raises HTTPException: with 403 code if the project teams (owner team name, responsible team name)
        """
        _ = self.get_by_user(artifact_id=artifact_id, user=user)
        self.delete_in_db(artifact_id)

    def get_by_user(self, artifact_id: int, user: User) -> Artifact:
        """
        Get an artifact by a user
        :param artifact_id: id of the artifact to get
        :param user: user making the query
        :raises HTTPException: with 404 code if no project is found
        :raises HTTPException: with 404 code if no plan is found
        :raises HTTPException: with 404 if no artifact is found
        :raises HTTPException: with 403 code if the project teams (owner team name, responsible team name)
        :return: the artifact found
        """
        artifact = self.get_in_db(artifact_id)
        plan = artifact.plan
        _ = self.project_handler.get_project(user=user, project_id=plan.project_id)
        return artifact
