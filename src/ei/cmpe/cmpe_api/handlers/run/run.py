"""
Module for the definition of RunHandler with its Artifactory and Terraform
dependencies

RunHandler is used for the processing of user data related to Run
"""

import time
import traceback
from datetime import UTC, datetime

from fastapi import BackgroundTasks, HTTPException, status
from loguru import logger
from requests.exceptions import HTTPError
from sqlalchemy.orm import Session

from ei.cmpe.cmpe_api.handlers.artifact import ArtifactHandler
from ei.cmpe.cmpe_api.handlers.artifact_archive import ArtifactArchiveHandler
from ei.cmpe.cmpe_api.handlers.run.base import BaseRunHandler
from ei.cmpe.cmpe_api.handlers.terraform import TerraformHandler
from ei.cmpe.cmpe_api.lib.terraform.schemas import Project, WorkspaceAttributesInput, WorkspaceOutput
from ei.cmpe.cmpe_api.orm.models import Run
from ei.cmpe.cmpe_api.orm.types import RegionStageEnum, RunTypeEnum, StageEnum
from ei.cmpe.cmpe_api.schemas import RunWrite, User
from ei.cmpe.cmpe_api.static import ORGANIZATION_NAME, WORKSPACE_LOCKED, WORKSPACE_NOT_FOUND


class RunHandler(BaseRunHandler):
    def __init__(
        self,
        session: Session,
        artifact_archive_handler: ArtifactArchiveHandler,
        artifact_handler: ArtifactHandler,
        terraform_handler: TerraformHandler,
    ):
        super().__init__(session=session, artifact_archive_handler=artifact_archive_handler)
        # Handler used throughout the handler
        self.artifact_handler = artifact_handler
        self.terraform_handler = terraform_handler

    def apply_destroy_run(self, run_id: str, run: Run, delayed: bool = True):
        """
        Apply a destroy run in Terraform and update its status in the database
        :param run_id: Terraform id of the destroy run to apply
        :run: database run associated to the tf destroy run
        :param delayed: True to wait 15 seconds before trying to apply, False otherwise
        """
        if delayed:
            time.sleep(15)  # Pause 15 seconds in order for run the to be planned

        try:
            self.terraform_handler.apply_run(run_id=run_id)
            tf_run = self.terraform_handler.get_run(run_id=run_id)
            run.status = tf_run.status.value
            run.last_run_date = datetime.now(UTC)
            self.crud.commit()
        except HTTPError as e:
            traceback.print_exc()
            logger.error(str(e))
            logger.error("Run was not paused for confirmation ; Apply not allowed.")

    def apply_run(self, run_id: str, run: Run, delayed: bool = True) -> Run:  # type: ignore[return]
        """
        Apply a run in Terraform and add data to the database
        :param run_id: Terraform id of the run to apply
        :param run: database run associated to the tf run
        :param delayed: True to wait 30 seconds before trying to apply, False otherwise
        :return: the DeploymentRun created
        """
        if delayed:
            time.sleep(30)  # Pause 30 seconds in order for run the to be planned

        # do apply
        try:
            self.terraform_handler.apply_run(run_id=run_id)

            tf_run = self.terraform_handler.get_run(run_id=run_id)

            run.status = tf_run.status.value
            run.last_run_date = datetime.now(UTC)
            self.crud.commit()
            return run
        except HTTPError as e:
            traceback.print_exc()
            logger.error(str(e))
            logger.error("Run was not paused for confirmation ; Apply not allowed.")

    def delete(self, run_id: int, user: User, background_tasks: BackgroundTasks | None = None) -> None:
        """
        Delete a user run, along with its terraform data
        :param run_id: id of the run to delete
        :param user: user making the query
        :param background_tasks: allow to run background tasks with FastAPI / Starlette
        """
        run = self.get_in_db(run_id=run_id)

        project = run.artifact_archive.artifact.plan.project
        workspace_name = project.name

        workspace = self.terraform_handler.get_workspace(organization_name="ei-cloud", workspace_name=workspace_name)
        if not workspace:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=WORKSPACE_NOT_FOUND)
        # Check if workspace is already locked (another run is in progress in the workspace)
        self.raise_workspace_locked(workspace)

        # Create the destroy run
        run_tf = self.terraform_handler.create_destroy_run(workspace.id)

        destroy_run = self.create_in_db(
            RunWrite(
                applicant=user.persoid,
                artifact_archive_id=run.artifact_archive_id,
                workspace_id=workspace.id,
                workspace_name=workspace.attributes.name,
                terraform_run_id=run_tf.id,
                stage=run.stage,
                run_type=RunTypeEnum.DESTROY,
                status=run_tf.status.value,
            )
        )
        background_tasks.add_task(self.apply_destroy_run, run_tf.id, destroy_run)  # type: ignore[union-attr]

    def deploy(self, artifact_id: int, stage: RegionStageEnum, user: User, background_tasks: BackgroundTasks) -> Run:
        """
        Handle a user request for the creation of terraform resources
        :param artifact_id: id of the artifact for which deploy its archive
        :param stage: stage for which deploy the archive of the artifact
        :param user: classic user or admin
        :param background_tasks: allow to run background tasks with FastAPI / Starlette
        :return:
        """
        # if stage == prod : check uat deployement
        if stage.get_stage() == StageEnum.PRD:
            self.artifact_handler.can_deploy_to_prod(artifact_id)

        # Get artifact archive
        artifact = self.artifact_handler.get_in_db(artifact_id=artifact_id)
        logger.debug(f"artefact from db: '{artifact.directory_path}'")

        artifact_archive = self.artifact_handler.push_archive(artifact=artifact, stage=stage)

        project = artifact_archive.artifact.plan.project
        workspace_name = project.name

        tfe_project_name = "-".join(workspace_name.split("-")[:2])
        # Download locally artifactory archive
        old_archive_path = self.artifact_archive_handler.download(artifact_archive)

        # Get Terraform workspace
        logger.debug(f"Workspace targeted: {ORGANIZATION_NAME} / {tfe_project_name} / {workspace_name}")
        workspace = self.terraform_handler.get_workspace(ORGANIZATION_NAME, workspace_name)

        if workspace:
            logger.debug(f"workspace_id:'{(workspace.id)}'")
            # Check if workspace is locked
            self.raise_workspace_locked(workspace)
        else:
            # if no workspace found, create one in the tefrraform project if exist
            logger.info("No workspace found, it will be create")
            tfe_project: Project = self.terraform_handler.get_project_from_name(ORGANIZATION_NAME, tfe_project_name)
            workspace_attributes = WorkspaceAttributesInput(name=workspace_name, description=project.description)
            workspace = self.terraform_handler.create_workspace(ORGANIZATION_NAME, tfe_project.id, workspace_attributes)
            logger.info(f"Workspace created: {ORGANIZATION_NAME} / {tfe_project}")

        # Rename tfvars file of the given stage
        archive_path = self.artifact_archive_handler.rename_archive_tfvars_file(
            archive_path=old_archive_path, stage=stage
        )

        tf_run = self.terraform_handler.create_run(workspace.id, archive_path)

        run = self.create_in_db(
            RunWrite(
                applicant=user.persoid,
                artifact_archive_id=artifact_archive.id,
                workspace_id=workspace.id,
                workspace_name=workspace.attributes.name,
                terraform_run_id=tf_run.id,
                stage=stage,
                run_type=RunTypeEnum.APPLY,
                status=tf_run.status.value,
            )
        )
        background_tasks.add_task(self.apply_run, tf_run.id, run)
        return run

    def get_run(self, user: User, run_id: int) -> Run:
        """
        Get a run, belonging to the user, from the database
        :param user: user making the query
        :param run_id: id of the run to get
        :raises HTTPException: with 404 code if the run is not found
        :raises: HTTPException with 403 code if the project owner team doesn't match any of the user teams
        :raises: HTTPException with 403 code if the project responsible team doesn't match any of the user teams
        :raises: HTTPException with 406 code if the project is deleted
        :return: a run
        """
        run = self.get_in_db(run_id)
        # TODO Add user filter
        return run

    @classmethod
    def raise_workspace_locked(cls, workspace: WorkspaceOutput):
        """
        Raise a 406 code HTTPException if the workspace is locked
        :param workspace: the workspace to check
        :raises HTTPException: with 406 code if the workspace is locked
        """
        logger.debug(f"Checking if workspace is locked: {workspace.id}")
        if workspace.locked:
            raise HTTPException(status_code=status.HTTP_406_NOT_ACCEPTABLE, detail=WORKSPACE_LOCKED)
