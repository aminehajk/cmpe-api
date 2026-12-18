"""
Module for the definition of ArtifactHandler

ArtifactHandler is used for the processing of user data related to Artifact,
and the creation of the artifact that will be pushed to Artifactory or
Terraform...
"""

import re
import tarfile
import tempfile
from collections.abc import Sequence
from os import PathLike
from pathlib import Path
from typing import Any

from fastapi import HTTPException, status
from fastapi_pagination import Page
from loguru import logger
from sqlalchemy.orm import Session

from ei.cmpe.cmpe_api.handlers.artifactory import ArtifactoryHandler
from ei.cmpe.cmpe_api.handlers.generic import DatabaseHandler
from ei.cmpe.cmpe_api.lib import ArtifactoryArchiveBuilder, CustomParams, HCLBuilder, HCLWriter
from ei.cmpe.cmpe_api.orm.crud import ArtifactArchiveCRUD
from ei.cmpe.cmpe_api.orm.models import Artifact, ArtifactArchive
from ei.cmpe.cmpe_api.orm.types import RegionStageEnum
from ei.cmpe.cmpe_api.schemas import ArtifactArchiveWrite
from ei.cmpe.cmpe_api.static import ARTIFACT_ARCHIVE_NOT_FOUND, ARTIFACTORY_URL_NOT_DEFINED


class BaseArtifactArchiveHandler(DatabaseHandler):
    def __init__(self, session: Session, artifactory_handler: ArtifactoryHandler):
        """
        :param session:
        :param artifactory_handler:
        """
        super().__init__(session)
        # Crud used throughout the handler
        self.crud = ArtifactArchiveCRUD(self.session)
        # Handler used throughout the handler
        self.artifactory_handler = artifactory_handler

    @classmethod
    def add_archive_tfvars(
        cls,
        artifact_archive: ArtifactArchive,
    ) -> PathLike | str:
        """
        Add a "terraform.tfvars" for a specific stage
        :param artifact_archive: artifact archive to which add its tfvars file
        """
        artifact = artifact_archive.artifact
        stage_str = artifact_archive.stage.value.lower()
        variables = artifact_archive.input_request
        logger.debug(f"artifact: {artifact}")
        logger.debug(f"stage: {stage_str}")
        logger.debug(f"variables: {variables}")
        terraform_tfvars = HCLBuilder.create_tfvars(variables)

        return HCLWriter.write_tfvars(
            directory_path=artifact.directory_path, tfvars_content=terraform_tfvars, suffix=stage_str
        )

    def create_in_db(self, payload: ArtifactArchiveWrite) -> ArtifactArchive:  # type: ignore[override]
        """
        Create a new artifact archive
        :param payload: Pydantic schema representing an artifact archive
        :raises HTTPException: with 404 code if the artifact does not exist
        :return: the artifact archive created
        """
        artifact_archive = self.crud.add(
            artifact_id=payload.artifact_id, input_request=payload.input_request, stage=payload.stage
        )
        self.crud.commit()
        return artifact_archive

    def create_artifact_archive_object(
        self, artifact: Artifact, stage: RegionStageEnum, payload: dict[str, Any]
    ) -> ArtifactArchive:
        """
        Create an artifactory archive
        The archive is created from a set of services.
        :param artifact: artifact to which create its archive
        :return: the artifact updated with the path to its archive created
        """
        logger.debug(f"Trying to create vars file for a stack => artifact-id:'{artifact.id}' - stage:'{stage}'")
        logger.debug(f"payload:'{payload}'")
        artifact_archive = self.create_in_db(
            payload=ArtifactArchiveWrite(artifact_id=artifact.id, input_request=payload, stage=stage)
        )
        return artifact_archive

    def delete_in_db(self, artifact_archive_id: int) -> None:
        """
        Delete artifact from the database
        :param artifact_id: id of the artifact to delete
        :raises HTTPException: with 404 if no artifact is found
        """
        artifact_archive = self.get_in_db(artifact_archive_id=artifact_archive_id)
        self.crud.delete(artifact_archive)
        self.session.commit()

    def download(self, artifact_archive: ArtifactArchive) -> PathLike:
        # check if the artifactory url is defined
        self.raise_artifactory_url(artifact_archive)

        url_path = Path(artifact_archive.artifactory_url)  # type: ignore[arg-type]
        archive_with_ext = url_path.stem
        module_archive_name = re.split(r".tar", archive_with_ext)[0]
        project = artifact_archive.artifact.plan.project
        package_name = project.responsible_robin_name.lower()
        package_version = project.name + "_" + artifact_archive.artifact.version
        logger.debug(f"Trying to get archive '{url_path}'")
        archive_fileobj = self.artifactory_handler.get_archive(
            artifactory_url=artifact_archive.artifactory_url,  # type: ignore[arg-type]
            stage=artifact_archive.stage.get_stage().value.lower(),
            package_name=package_name,
            package_version=package_version,
        )
        logger.debug("Trying to save archive  ")
        archive_path = self.artifactory_handler.save_archive(archive_fileobj, archive_prefix=module_archive_name)
        logger.info(f"Archive '{artifact_archive.artifactory_url}' download and stored to : '{archive_path}'.")
        return archive_path

    def fetch_in_db(
        self, artifact_id: int | None = None, params: CustomParams | None = None
    ) -> Page | Sequence[ArtifactArchive]:
        """
        Get artifacts from the database
        :return: list of artifacts
        """
        return self.crud.fetch(artifact_id, params)

    def get_in_db(self, artifact_archive_id: int) -> ArtifactArchive:
        """
        Get one artifact archive from the database
        :param artifact_id: id of the artifact to get
        :raises HTTPException: with 404 if no artifact is found
        :return: the artifact found
        """
        artifact_archive = self.crud.get(artifact_archive_id)
        self.raise_not_found(entity=artifact_archive, message=ARTIFACT_ARCHIVE_NOT_FOUND)
        return artifact_archive  # type: ignore[return-value]

    def get_archive_from_stage(self, artifact_id: int, stage: RegionStageEnum) -> ArtifactArchive:
        """
        Retrieves an ArtifactArchive associated with a specific Artifact and stage

        :param artifact : the artifact
        :param stage (RegionStageEnum): the stage associated with the archive
        :raises HTTPException: with 404 if no ArtifactArchive is found
        :return ArtifactArchive: the found ArtifactArchive instance
        """
        try:
            artifact_archive = self.session.query(ArtifactArchive).filter_by(artifact_id=artifact_id, stage=stage).one()
            return artifact_archive
        except Exception:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail=f"Artifact archive not found for the stage {stage}."
            ) from None

    def publish(
        self,
        artifact_archive: ArtifactArchive,
        archive_path: Path,
        package_name: str,
        package_version: str,
    ):
        """
        Publish to an artifactory instance, an archive of the artifact in parameter
        :param archive_path: Path to the archive file to publish.
        :param artifact_archive: ArtifactArchive object to update with the URL.
        :param package_name: package name of the arifact in repo.
        :param package_version: version of the artifact in repo.
        """
        # verify if archive is valid before upload
        ArtifactoryArchiveBuilder.verify_archive(archive_path)
        stage = artifact_archive.stage
        artifact_archive.artifactory_url = self.artifactory_handler.post_archive(
            archive_path=archive_path, stage=stage, package_name=package_name, package_version=package_version
        )
        logger.info(
            f"Published archive '{package_version}' to repository internal-terraform-{stage}/project/{package_name}"
        )
        self.crud.commit()

    @classmethod
    def rename_archive_tfvars_file(cls, archive_path: PathLike[Any], stage: RegionStageEnum) -> Path:
        """
        Extracts the archive, rename tfvars file, and then recompresses it.

        :param archive_path: Path to the compressed archive to update.
        :param stage: stage of the tfvars file to rename.
        :return: Directory where the updated archive is located.
        """
        archive_path = Path(archive_path)
        file_name = f"terraform.{stage.value.lower()}.tfvars"
        new_file_name = "terraform.auto.tfvars"

        with tempfile.TemporaryDirectory() as temp_dir:
            temp_dir_path = Path(temp_dir)

            # Extract the archive into the temporary directory
            with tarfile.open(archive_path, "r:gz") as tar:
                tar.extractall(path=temp_dir_path, filter="data")

            # Locate the file to rename and rename it
            old_file_path = temp_dir_path / file_name
            if old_file_path.exists():
                logger.info(
                    f"rename file '{old_file_path}' to {new_file_name} for {stage}. File extracted from {archive_path}."
                )
                old_file_path.rename(temp_dir_path / new_file_name)
            else:
                raise FileNotFoundError(f"{file_name} not found in the archive.")

            # Recompress the archive, overwriting the original
            with tarfile.open(archive_path, "w:gz") as tar:
                for file in temp_dir_path.rglob("*"):
                    tar.add(file, arcname=file.relative_to(temp_dir_path))

        # Return the archive's directory
        return archive_path

    def raise_artifactory_url(self, artifact_archive) -> None:
        """
        Check and raise exceptions if the artifactory url of an artifact_archive is not
        defined yet
        :raises HTTPException: with 425 code if the artifact_archive attribute is not defined
        """
        if not artifact_archive.artifactory_url:
            raise HTTPException(status_code=status.HTTP_425_TOO_EARLY, detail=ARTIFACTORY_URL_NOT_DEFINED)
