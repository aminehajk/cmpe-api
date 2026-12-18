"""
Module of definition the CRUD class of the model Service
"""

from collections.abc import Sequence
from typing import Any

from fastapi_pagination import Page
from fastapi_pagination.ext.sqlalchemy import paginate
from sqlalchemy import Select, asc, select

from ei.cmpe.cmpe_api.lib import CustomParams
from ei.cmpe.cmpe_api.orm.crud.generic import CRUD
from ei.cmpe.cmpe_api.orm.models import Service
from ei.cmpe.cmpe_api.orm.types import CategoryEnum, PlatformEnum, StageEnum, ToolEnum


class ServiceCRUD(CRUD[Service]):
    @classmethod
    def _filter_name(cls, query: Select, name: str | None = None) -> Select:
        """
        Add a filter to the query in parameters on `name` attribute
        with LIKE expression
        :param query: query to add a filter on
        :param name: name of the project to filter
        :return: the query updated
        """
        if name:
            query = query.where(Service.name.like(f"%{name}%"))
        return query

    def add(
        self,
        name: str,
        artifactory_url: str,
        version: str,
        input_form: list[dict[str, Any]],
        owner_team_name: str,
        platform: PlatformEnum,
        service_category: CategoryEnum,
        pipeline: str,
        stage: StageEnum,
        tool: ToolEnum,
    ) -> Service:
        """
        Create and add a service to the session / database
        Need to be committed afterward
        :param name: name of the service
        :param artifactory_url: url to the artifactory module
        :param version: version of the service
        :param input_form: form for the service
        :param owner_team_name: team owner of the service
        :param platform: platform of the service
        :param service_category: category of the service
        :param pipeline: pipeline of the service
        :param stage: stage of the service
        :param tool: tool of the service
        :return: the service created
        """
        service = Service(
            name=name,
            artifactory_url=artifactory_url,
            version=version,
            input_form=input_form,
            owner_team_name=owner_team_name,
            platform=platform,
            category=service_category,
            pipeline=pipeline,
            stage=stage,
            tool=tool,
        )
        self.session.add(service)
        return service

    def fetch(
        self,
        astro_team_name: str | None = None,
        name: str | None = None,
        platform: PlatformEnum | None = None,
        service_category: CategoryEnum | None = None,
        pipeline: str | None = None,
        stage: StageEnum | None = None,
        tool: ToolEnum | None = None,
        params: CustomParams | None = None,
    ) -> Page | Sequence[Service]:
        """
        Fetch a list of services from the database
        :param astro_team_name: name of the astro team to filter on
        :param name: name of the service to filter on
        :param platform: platform to filter on
        :param service_category: category of the service to filter on
        :param pipeline: pipeline of the service to filter on
        :param stage: stage of the service to filter on
        :param tool: tool to filter on
        :return: a list of services
        """
        query = select(Service).order_by(asc(Service.id))
        # Add service name filter
        query = self._filter_name(query, name)
        # Add filters
        query = self._add_filters(
            query,
            owner_team_name=astro_team_name,
            platform=platform,
            tool=tool,
            category=service_category,
            pipeline=pipeline,
            stage=stage,
        )

        if params and params.size is not None:
            return paginate(self.session, query, params)
        stmt = self.session.scalars(query)
        return stmt.all()

    def get(self, service_id: int) -> Service | None:
        """
        Get one service, or none, from the database
        :param service_id: id of the service
        :return: the service found, None otherwise
        """
        query = select(Service).where(Service.id == service_id)
        stmt = self.session.scalars(query)
        return stmt.one_or_none()

    def get_from_name(self, name: str) -> Sequence[Service]:
        """
        Get services based on name from the database
        :param name: name of the service
        :return: the services found
        """
        query = select(Service).where(Service.name == name)
        stmt = self.session.scalars(query)
        return stmt.all()

    def get_from_name_and_version(self, name: str, version: str) -> Service | None:
        """
        Get service, or none, based on name and version from the database
        :param name: name of the service
        :param version: version of the service
        :return: the service found
        """
        query = select(Service).where(Service.name == name, Service.version == version)
        stmt = self.session.scalars(query)
        return stmt.one_or_none()
