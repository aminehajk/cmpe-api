"""
Module for the definition of a basic RunHandler. It is only and mainly used
for database operations.

For more check service.py, below.
"""

import re
from collections.abc import Sequence
from pathlib import Path

import hcl2
from fastapi import HTTPException, status
from fastapi_pagination import Page
from loguru import logger
from sqlalchemy.orm import Session

from ei.cmpe.cmpe_api.handlers.artifactory import ArtifactoryHandler
from ei.cmpe.cmpe_api.handlers.generic import DatabaseHandler
from ei.cmpe.cmpe_api.handlers.team import AstroTeamHandler
from ei.cmpe.cmpe_api.lib import CustomParams
from ei.cmpe.cmpe_api.lib.artifactory import ArtifactoryArchiveBuilder
from ei.cmpe.cmpe_api.orm.crud import ServiceCRUD
from ei.cmpe.cmpe_api.orm.models import Service, TeamToService
from ei.cmpe.cmpe_api.orm.types import CategoryEnum, PlatformEnum, StageEnum, ToolEnum
from ei.cmpe.cmpe_api.schemas import ServiceWrite


class BaseServiceHandler(DatabaseHandler):
    def __init__(self, session: Session, artifactory_handler: ArtifactoryHandler):
        super().__init__(session)
        self.crud = ServiceCRUD(session)
        self.artifactory_handler = artifactory_handler

    @staticmethod
    def _sanitize_service_name(name: str) -> str:
        """
        Cleans the service name to ensure HCL / DB / Shell compatibility.

        Applied rules:
        - Conversion to lowercase (De facto standard for HCL/DB)
        - Replacement of non-alphanumeric characters (except underscores) with '_'
        - Avoids duplicate underscores
        - If the name starts with a digit, adds a 'svc_' prefix (Invalid in HCL)
        """
        if not name:
            return name

        original_name = name
        sanitized_name = re.sub(r"[^a-z0-9_]", "_", name.lower())
        sanitized_name = re.sub(r"_+", "_", sanitized_name)

        if sanitized_name and sanitized_name[0].isdigit():
            sanitized_name = "svc_" + sanitized_name

        if original_name != sanitized_name:
            logger.warning(
                f"The service name '{original_name}' has been normalized to '{sanitized_name}' "
                "to comply with HCL/DB rules (unauthorized characters detected)."
            )

        return sanitized_name

    def create(self, payload: ServiceWrite) -> Service:
        """
        Create a new service
        If the payload does not contain an `input_form` attribute, it is
        automatically filled by the data in `variables.tf` file of the archive
        pulled
        :param payload: Pydantic schema representing a service
        :raises: HTTPException with 406 code if the service already exists
        :raises: HTTPException with 404 code if the Astro team is not found
        :return: the service created
        """
        if payload.input_form and any(payload.input_form):
            safe_payload = payload.model_copy(update={"name": self._sanitize_service_name(payload.name)})
            service = self.create_in_db(safe_payload)
        else:
            service = self.create_from_archive(payload)
        return service

    def create_in_db(self, payload: ServiceWrite) -> Service:  # type: ignore[override]
        """
        Create a new service into the database
        :param payload: Pydantic schema representing a service
        :raises: HTTPException with 406 code if the service already exists
        :raises: HTTPException with 404 code if the Astro team is not found
        :return: the service created
        """
        service_crud = ServiceCRUD(self.session)

        # Check if the service already exists
        service_db = service_crud.get_from_name_and_version(payload.name, payload.version)
        if service_db:
            raise HTTPException(status_code=status.HTTP_406_NOT_ACCEPTABLE, detail="Service already exists")
        # Check if the Astro team exists
        _ = AstroTeamHandler(self.session).get_in_db(payload.owner_team_name)

        service_db = service_crud.add(
            name=payload.name,
            artifactory_url=payload.artifactory_url,
            version=payload.version,
            input_form=payload.input_form,  # type: ignore[arg-type]
            owner_team_name=payload.owner_team_name,
            platform=payload.platform,
            service_category=payload.category,
            pipeline=payload.pipeline,
            stage=payload.stage,
            tool=payload.tool,
        )
        self.session.commit()
        return service_db

    def create_from_archive(self, payload: ServiceWrite) -> Service:
        """
        Create a new service into the database from an Artifactory archive url
        :param payload: Pydantic schema representing a service
        :raises: HTTPException with 406 code if the service already exists
        :raises: HTTPException with 404 code if the Astro team is not found
        :return: the service created
        """
        archive_name_for_artifactory = payload.name

        url_path = Path(payload.artifactory_url)
        archive_with_ext = url_path.name
        match = re.search(r"\..*", archive_with_ext)
        ext = match.group() if match else None

        archive_fileobj = self.artifactory_handler.get_archive(
            artifactory_url=payload.artifactory_url,
            stage=payload.stage.value.lower(),
            package_name=archive_name_for_artifactory,
            package_version=payload.version,
            pipeline=payload.pipeline,
        )
        archive_path = self.artifactory_handler.save_archive(
            archive_fileobj, archive_prefix=payload.name, archive_suffix=ext
        )

        logger.info(f"create input form from archive : {archive_path}")
        files = ArtifactoryArchiveBuilder.get_example_files_from_archive(archive_path)

        # Build input form from variables.tf
        variable_tf = hcl2.loads(files["variables.tf"])
        template = []
        for variable in variable_tf["variable"]:
            variable_name, variable_dict = next(iter(variable.items()))
            template_dict = {"name": variable_name, "type": variable_dict["type"], "required": True}
            if "description" in variable_dict:
                template_dict["description"] = variable_dict["description"]

            if "default" in variable_dict:
                template_dict["default"] = variable_dict["default"]
                template_dict["required"] = False

            template.append(template_dict)

        sanitized_name = self._sanitize_service_name(payload.name)

        return self.create_in_db(
            ServiceWrite(
                name=sanitized_name,
                artifactory_url=payload.artifactory_url,
                version=payload.version,
                input_form=template,
                owner_team_name=payload.owner_team_name,
                platform=payload.platform,
                tool=payload.tool,
                category=payload.category,
                pipeline=payload.pipeline,
                stage=payload.stage,
            )
        )

    def delete_in_db(self, service_id: int) -> None:
        """
        Delete a service from the database
        :param service_id: id of the service to delete
        :raises: HTTPException with 404 code if no service is found
        """
        service_crud = ServiceCRUD(self.session)

        service = self.get_in_db(service_id)
        service_crud.delete(service)
        self.session.commit()

    def fetch_in_db(
        self,
        name: str | None = None,
        owner_team_name: str | None = None,
        platform: PlatformEnum | None = None,
        service_category: CategoryEnum | None = None,
        pipeline: str | None = None,
        stage: StageEnum | None = None,
        tool: ToolEnum | None = None,
        params: CustomParams | None = None,
    ) -> Page | Sequence[Service]:
        """
        Fetch services from the database
        :param name: name of the service to filter on
        :param owner_team_name: name of the owner team name to filter on
        :param platform: platform to filter on
        :param service_category: type of service to filter on
        :param tool: type of tool to filter on
        :param pipeline: repo pipeline to filter on
        :param stage: stage to filter on
        :return: list of services
        """
        return ServiceCRUD(self.session).fetch(
            astro_team_name=owner_team_name,
            name=name,
            platform=platform,
            service_category=service_category,
            pipeline=pipeline,
            stage=stage,
            tool=tool,
            params=params,
        )

    def get_in_db(self, service_id: int) -> Service:
        """
        Get a service from the database
        :param service_id: id of the service to fetch
        :raises: HTTPException with 404 code if no service is found
        :return: a service
        """
        service = ServiceCRUD(self.session).get(service_id)
        if not service:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Service not found.")
        return service

    def get_in_db_from_name(self, service_name: str) -> Sequence[Service]:
        """
        Get a list of services from the database from a name
        :param service_name: name of the service to fetch
        :raises: HTTPException with 404 code if no service is found
        :return: a service
        """
        services = ServiceCRUD(self.session).get_from_name(service_name)
        if not services:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No service found.")
        return services

    def get_teams_in_db(self, service_id: int) -> list[TeamToService]:
        """
        Get the teams from a service from the database
        :param service_id: id of the service to fetch
        :raises: HTTPException with 404 code if no service is found
        :return: list of teams allowed to use the service
        """
        service = self.get_in_db(service_id)
        return service.teams

    def update_in_db(self, service_id: int, payload: ServiceWrite) -> Service:  # type: ignore[override]
        """
        Update a service from the database
        :param service_id: id of the service to update
        :param payload: Pydantic schema representing a service
        :raises: HTTPException with 404 code if the service is not found
        :raises: HTTPException with 404 code if the Astro team is not found
        :raises: HTTPException with 404 code if the type of service is not found
        :raises: HTTPException with 404 code if the platform is not found
        :return: the service updated
        """
        # Check if the service exists
        service_db = self.get_in_db(service_id)
        # Check if the Astro team exists
        _ = AstroTeamHandler(self.session).get_in_db(payload.owner_team_name)

        service_db.name = self._sanitize_service_name(payload.name)
        service_db.artifactory_url = str(payload.artifactory_url)
        service_db.version = payload.version
        service_db.input_form = payload.input_form  # type: ignore[assignment]
        service_db.owner_team_name = payload.owner_team_name
        service_db.platform = payload.platform
        service_db.category = payload.category
        service_db.pipeline = payload.pipeline
        service_db.stage = payload.stage
        service_db.tool = payload.tool
        self.session.commit()

        return service_db

    def get_service_versions(self, name: str) -> list[str]:
        """
        Args:
            name (str): service name for which we get all versions

        Returns:
            : a list of versions
        """
        services = self.crud.get_from_name(name)
        versions = [service.version for service in services]
        return versions
