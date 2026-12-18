"""
Module for the definition of BaseArtifactArchiveHandler

BaseArtifactArchiveHandler is used for the processing of user data related to
ArtifactArchive, and the creation of the artifactArchive that will be pushed to
Artifactory or Terraform...
"""

from sqlalchemy.orm import Session

from ei.cmpe.cmpe_api.handlers.artifact_archive.base import BaseArtifactArchiveHandler
from ei.cmpe.cmpe_api.handlers.artifactory import ArtifactoryHandler
from ei.cmpe.cmpe_api.handlers.project import ProjectHandler
from ei.cmpe.cmpe_api.orm.models import ArtifactArchive
from ei.cmpe.cmpe_api.schemas import User


class ArtifactArchiveHandler(BaseArtifactArchiveHandler):
    def __init__(self, session: Session, artifactory_handler: ArtifactoryHandler):
        """
        :param session:
        :param artifactory_handler:
        """
        super().__init__(session=session, artifactory_handler=artifactory_handler)
        # Handler used throughout the handler
        self.project_handler = ProjectHandler(session)

    def delete_by_user(self, artifact_archive_id: int, user: User) -> None:
        """
        Delete artifact archive by a user
        :param artifact_archive_id: id of the artifact archive to delete
        :param user: user making the query
        :raises HTTPException: with 404 if no project is found
        :raises HTTPException: with 404 if no artifact archive is found
        :raises HTTPException: with 403 code if the project teams (owner team name, responsible team name)
        """
        _ = self.get_by_user(artifact_archive_id=artifact_archive_id, user=user)
        self.delete_in_db(artifact_archive_id)

    def get_by_user(self, artifact_archive_id: int, user: User) -> ArtifactArchive:
        """
        Get an artifact archive by a user
        :param artifact_archive_id: id of the artifact archive to get
        :param user: user making the query
        :raises HTTPException: with 404 code if no project is found
        :raises HTTPException: with 404 if no artifact archive is found
        :raises HTTPException: with 403 code if the project teams (owner team name, responsible team name)
        :return: the artifact found
        """
        artifact_archive = self.get_in_db(artifact_archive_id)
        artifact = artifact_archive.artifact
        plan = artifact.plan
        _ = self.project_handler.get_project(user=user, project_id=plan.project_id)
        return artifact_archive
