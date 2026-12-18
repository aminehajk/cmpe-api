"""
Module for the definition of ArtifactHandler

ArtifactHandler is used for the processing of user data related to Artifact,
and the creation of the artifact that will be pushed to Artifactory or
Terraform...
"""

import pprint
import re
from collections.abc import Sequence
from os import PathLike, getenv
from pathlib import Path
from typing import IO

from fastapi import HTTPException, status
from fastapi_pagination import Page
from loguru import logger
from sqlalchemy.orm import Session

from ei.cmpe.cmpe_api.handlers.artifact_archive import ArtifactArchiveHandler
from ei.cmpe.cmpe_api.handlers.artifactory import ArtifactoryHandler
from ei.cmpe.cmpe_api.handlers.generic import DatabaseHandler
from ei.cmpe.cmpe_api.handlers.plan import PlanHandler
from ei.cmpe.cmpe_api.lib import (
    ArtifactoryArchiveBuilder,
    CustomParams,
    HCLBuilder,
    HCLReader,
    HCLWriter,
    parse_terraform_type,
)
from ei.cmpe.cmpe_api.orm.crud import ArtifactCRUD
from ei.cmpe.cmpe_api.orm.models import Artifact, ArtifactArchive
from ei.cmpe.cmpe_api.orm.types import RegionStageEnum
from ei.cmpe.cmpe_api.schemas import ArtifactForm, ArtifactWrite
from ei.cmpe.cmpe_api.static import (
    ARTIFACT_DIRECTORY_NOT_DEFINED,
    ARTIFACT_DIRECTORY_NOT_FOUND,
    ARTIFACT_FILE_NOT_FOUND,
    ARTIFACT_NOT_FOUND,
    ARTIFACT_NOT_TESTED_TO_UAT,
)


class BaseArtifactHandler(DatabaseHandler):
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
        super().__init__(session)
        # Crud used throughout the handler
        self.crud = ArtifactCRUD(self.session)
        # Handler used throughout the handler
        self.artifactory_handler = artifactory_handler
        self.plan_handler = plan_handler
        self.artifact_archive_handler = artifact_archive_handler

    @classmethod
    def create_directory(cls, directory_name: str) -> PathLike | str:
        """
        Create the directory that will be used for the artifact
        :param directory_name: name of the directory / artifact to create
        :return: the path to the directory of the artifact
        """
        artifact_base_path = getenv("ARTIFACT_BASE_PATH", "/volumes/artifacts")
        artifact_path = Path(artifact_base_path) / directory_name
        artifact_path.mkdir(parents=True, exist_ok=True)
        logger.info(f"Created directory for artifact: '{artifact_path}'")
        return str(artifact_path)

    def create_in_db(self, payload: ArtifactWrite) -> Artifact:  # type: ignore[override]
        """
        Create a new artifact
        :param payload: Pydantic schema representing an artifact
        :raises HTTPException: with 404 code if the plan does not exist
        :return: the artifact created
        """
        # Check if the plan exist
        _ = self.plan_handler.get_in_db(payload.plan_id)
        artifact = self.crud.add(
            plan_id=payload.plan_id,
            directory_path=payload.directory_path,
        )
        self.crud.commit()
        return artifact

    def update_in_db(self, artifact_id: int, data: ArtifactWrite) -> Artifact:  # type: ignore[override]
        """
        Update an artifact in the database
        :param artifact_id: id of the artifact to update
        :param data: Pydantic schema representing an artifact
        :raises: HTTPException: with 404 code if no artifact is found
        :return: the artifact updated
        """
        # Check if the artifact exists
        artifact = self.get_in_db(artifact_id)

        artifact.plan_id = data.plan_id
        artifact.directory_path = data.directory_path

        self.session.commit()
        return artifact

    def create_hcl_files(self, plan_id: int) -> Artifact:
        """
        Create an artifact.
        The archive is created from a set of services.
        :param plan_id: plan to which create the artifact
        :raises HTTPException: with 404 code if no project is found
        :raises HTTPException: with 404 code if no plan is found
        :return: the archive created
        """
        # Check plan
        plan = self.plan_handler.get_in_db(plan_id=plan_id)

        root_main = ""
        root_variables = ""
        list_providers = []

        for plan_service in plan.services:
            service = plan_service.service

            count = plan_service.count
            name = service.name
            url = service.artifactory_url

            url_path = Path(url)
            archive_with_ext = url_path.name
            match = re.search(r"\..*", archive_with_ext)
            ext = match.group() if match else None
            module_archive_name = re.split(r".tar", archive_with_ext)[0]

            archive_fileobj = self.artifactory_handler.get_archive(
                artifactory_url=service.artifactory_url,
                stage=service.stage.value.lower(),
                package_name=service.name,
                package_version=service.version,
                pipeline=service.pipeline,
            )

            archive_path = self.artifactory_handler.save_archive(
                archive_fileobj, archive_prefix=module_archive_name, archive_suffix=ext
            )

            logger.info(f"extract hcl files from archive : {archive_path}")
            tf_files = ArtifactoryArchiveBuilder.get_example_files_from_archive(archive_path=archive_path)

            if "provider.tf" in tf_files:
                list_providers.append(tf_files["provider.tf"])
            if "providers.tf" in tf_files:
                list_providers.append(tf_files["providers.tf"])

            for i in range(count):
                reference = f"{name}_{i}"
                # since warp is not ready yet, the source variable will be artifactory_url
                module_archive_name = url
                new_main = HCLBuilder.build_main_tf(
                    module_archive_name, reference, tf_files["main.tf"], module_version=service.version
                )

                new_variables = HCLBuilder.build_variables_tf(reference, tf_files["variables.tf"])

                root_main += "\n" + new_main
                root_variables += "\n" + new_variables

        root_provider = HCLBuilder.build_providers_tf(list_providers)

        # Create artifact object
        artifact = self.create_in_db(payload=ArtifactWrite(plan_id=plan.id))

        # Create directory
        directory_name = f"{plan.project.name}/{artifact.id}"
        directory_path = self.create_directory(directory_name)

        # Write content to disk
        HCLWriter.write_main_tf(directory_path, root_main)
        HCLWriter.write_variables_tf(directory_path, root_variables)
        HCLWriter.write_providers_tf(directory_path, root_provider)

        # update artifact with directory
        artifact = self.update_in_db(artifact.id, ArtifactWrite(plan_id=plan.id, directory_path=str(directory_path)))
        return artifact

    def validate_artifact(self, artifact: Artifact) -> Artifact:
        """
        Validate an artifact by creating SDEV archive and publish it to artifactory
        :param artifact: the artifact to validate.
        :return: the artifact updated with the artifactory_url for each archive
        """
        _ = self.push_archive(artifact=artifact, stage=RegionStageEnum.SDEV)
        artifact.validated = True
        self.crud.commit()
        return artifact

    def push_archive(self, artifact: Artifact, stage: RegionStageEnum) -> ArtifactArchive:
        """
        Create a stage archive and publish it to artifactory
        Each archive is published to a specific repository, with its name adjusted
        based on the corresponding stage.
        :param artifact: the artifact for which archives are created and published.
        :param artifact: stage to which push the archive
        """
        logger.trace(f"artifact: '{pprint.pprint(artifact)}' stage:'{pprint.pprint(stage)}'")
        try:
            artifact_archive = self.artifact_archive_handler.get_archive_from_stage(
                artifact_id=artifact.id, stage=stage
            )
        except HTTPException as e:
            if e.status_code == status.HTTP_404_NOT_FOUND and stage == RegionStageEnum.SDEV:
                artifact_archive = None
            else:
                raise

        if artifact_archive:
            archive_name = "cmpe_" + artifact.plan.project.name + "_" + artifact.version
            archive_name = archive_name.lower()
            # Create a temporary archive file for the artifact
            temp_archive = self.create_archive(artifact, archive_name)
            # Publish the archive
            robin_application_name = artifact.plan.project.responsible_robin_name.lower()
            self.artifact_archive_handler.publish(
                artifact_archive=artifact_archive,
                archive_path=Path(temp_archive.name),
                package_name=robin_application_name,
                package_version=archive_name,
            )

            # Clean up temporary file after publishing
            Path(temp_archive.name).unlink(missing_ok=True)
            artifact_archive = self.artifact_archive_handler.get_in_db(artifact_archive_id=artifact_archive.id)
        return artifact_archive  # type: ignore[return-value]

    def create_archive(self, artifact: Artifact, archive_name: str) -> IO:
        """
        Create artifactory local archive for the artifact
        The archives are created from a set of services and stages.
        :param artifact: artifact for which create an archive
        :return: The temporary archive file created.
        """
        artifact_archives = artifact.artifact_archives
        for artifact_archive in artifact_archives:
            self.artifact_archive_handler.add_archive_tfvars(artifact_archive)

        temp_archive = ArtifactoryArchiveBuilder.build_archive(
            archive_name=archive_name,
            directory_path=artifact.directory_path,  # type: ignore[arg-type]
        )
        logger.info(f"Creating archive from '{artifact.directory_path}' to '{temp_archive.name}'.")

        return temp_archive

    def delete_in_db(self, artifact_id: int) -> None:
        """
        Delete artifact from the database
        :param artifact_id: id of the artifact to delete
        :raises HTTPException: with 404 if no artifact is found
        """
        artifact = self.get_in_db(artifact_id=artifact_id)
        self.crud.delete(artifact)
        self.session.commit()

    def fetch_in_db(self, plan_id: int | None = None, params: CustomParams | None = None) -> Page | Sequence[Artifact]:
        """
        Get artifacts from the database
        :return: list of artifacts
        """
        return self.crud.fetch(plan_id, params)

    def get_stages(self, artifact_id: int) -> list[RegionStageEnum]:
        """
        Retrieves all stages associated with a given artifact by inspecting its archives.

        :param artifact_id : artifact id for which get the stages list
        :return list[RegionStageEnum]: A list of stages associated with the specified artifact.
        """
        # Query the database for all stages of the given artifact ID
        stages = self.session.query(ArtifactArchive.stage).filter_by(artifact_id=artifact_id).all()

        # Extract stages from query results
        return [stage[0] for stage in stages]

    def get_file(
        self,
        artifact: Artifact,
        file_name: str,
    ) -> PathLike:
        """
        Get a local file of the artifact
        :param artifact: artifact from which get its file
        :param file_name: file to get, either main.tf, providers.tf, variables.tf or a saved terrraform.tfvars file
        :return: the local path to the file
        """
        self.raise_directory_path(artifact)

        local_path = Path(artifact.directory_path, file_name)  # type: ignore[arg-type]
        if not local_path.exists():
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=ARTIFACT_FILE_NOT_FOUND)

        return local_path

    def get_form(self, artifact) -> list[ArtifactForm]:
        """
        Get the variable form of the artifact
        :param artifact: artifact from which get its file
        :return: the list of variables with theirs details the user must fill for each stage of its runs
        """
        self.raise_directory_path(artifact)

        services = []  # Stores all processed services

        # Read HCL variables from the artifact directory
        variables_hcl = HCLReader.read_variables_tf(directory_path=artifact.directory_path)
        variables_data = variables_hcl.get("variable", [])

        # Iterate through services defined in the artifact's plan
        for plan_service in artifact.plan.services:
            for iteration in range(plan_service.count):  # Iterate based on the service count
                service = plan_service.service
                service_name = service.name
                service_dict = {"service_id": service.id, "iteration": iteration, "variables": []}

                # look for the variables of the service
                for variable_hcl in variables_data:
                    variable_name, variable_details = next(iter(variable_hcl.items()))

                    # if the variable_name don't match the service skip
                    match = re.match(rf"{service_name}_{iteration}-(.*)", variable_name)
                    if not match:
                        continue

                    base_type, type_detail = parse_terraform_type(variable_details["type"])
                    service_variable = {"name": variable_name, "type": base_type, "typedetail": type_detail}

                    if "description" in variable_details:
                        service_variable["description"] = variable_details["description"]

                    if "default" in variable_details:
                        service_variable["default"] = variable_details["default"]
                    else:
                        service_variable["required"] = True

                    variable = {
                        "service_variable": service_variable,
                        "label": match.group(1),
                    }

                    if "validation" in variable_details:
                        variable["validation"] = variable_details["validation"]

                    if "error_message" in variable_details:
                        variable["error_message"] = variable_details["error_message"]

                    service_dict["variables"].append(variable)

                services.append(service_dict)

        return [ArtifactForm(**service) for service in services]

    def get_in_db(self, artifact_id: int) -> Artifact:
        """
        Get one artifact from the database
        :param artifact_id: id of the artifact to get
        :raises HTTPException: with 404 if no artifact is found
        :return: the artifact found
        """
        artifact = self.crud.get(artifact_id)
        self.raise_not_found(entity=artifact, message=ARTIFACT_NOT_FOUND)
        return artifact  # type: ignore[return-value]

    @classmethod
    def raise_directory_path(cls, artifact) -> None:
        """
        Check and raise exceptions if the directory path of an artifact is not
        defined yet, or not locally available on the disk
        :raises HTTPException: with 425 code if the artifact attribute is not defined
        :raises HTTPException: with 404 code if the directory path is not locally found on the disk
        """
        if not artifact.directory_path:
            raise HTTPException(status_code=status.HTTP_425_TOO_EARLY, detail=ARTIFACT_DIRECTORY_NOT_DEFINED)

        directory_path = Path(artifact.directory_path)
        if not directory_path.exists():
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=ARTIFACT_DIRECTORY_NOT_FOUND)

    def can_deploy_to_prod(self, artifact_id: int) -> None:
        """
        Check if the artifact has any associated ArtifactArchive UAT with a Run
        :raises HTTPException: with 425 code if the artifact archive is not deployed to uat
        """
        exists = (
            self.session.query(ArtifactArchive.id)
            .filter(
                ArtifactArchive.artifact_id == artifact_id,
                ArtifactArchive.stage.in_([RegionStageEnum.SUAT, RegionStageEnum.LUAT]),
                ArtifactArchive.runs.any(),
            )
            .first()
        )

        if not exists:
            raise HTTPException(status_code=status.HTTP_425_TOO_EARLY, detail=ARTIFACT_NOT_TESTED_TO_UAT)
