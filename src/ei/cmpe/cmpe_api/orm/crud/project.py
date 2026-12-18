"""
Module for the definition of the CRUD class for the Project model
"""

from collections.abc import Sequence

from fastapi_pagination import Page
from fastapi_pagination.ext.sqlalchemy import paginate
from sqlalchemy import Select, asc, select

from ei.cmpe.cmpe_api.lib import CustomParams
from ei.cmpe.cmpe_api.orm.crud.generic import CRUD
from ei.cmpe.cmpe_api.orm.models import Project
from ei.cmpe.cmpe_api.orm.types import ProjectTypeEnum


class ProjectCRUD(CRUD[Project]):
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
            query = query.where(Project.name.like(f"%{name}%"))
        return query

    @classmethod
    def _filter_suffix(cls, query: Select, suffix: str | None = None) -> Select:
        """
        Add a filter to the query in parameters on `suffix` attribute
        with LIKE expression
        :param query: query to add a filter on
        :param suffix: suffix of the project to filter on
        :return: the query updated
        """
        if suffix:
            query = query.where(Project.suffix.like(f"%{suffix}%"))
        return query

    @classmethod
    def _filter_administration_group(cls, query: Select, administration_group: str | None = None) -> Select:
        """
        Add a filter to the query in parameters on `administration_group` attribute
        with LIKE expression
        :param query: query to add a filter on
        :param administration_group: administration_group of the project to filter on
        :return: the query updated
        """
        if administration_group:
            query = query.where(Project.administration_group.like(f"%{administration_group}%"))
        return query

    @classmethod
    def _filter_distribution_list(cls, query: Select, distribution_list: str | None = None) -> Select:
        """
        Add a filter to the query in parameters on `distribution_list` attribute
        with LIKE expression
        :param query: query to add a filter on
        :param distribution_list: distribution_list of the project to filter on
        :return: the query updated
        """
        if distribution_list:
            query = query.where(Project.distribution_list.like(f"%{distribution_list}%"))
        return query

    @classmethod
    def _filter_ad_organizational_unit(cls, query: Select, ad_organizational_unit: str | None = None) -> Select:
        """
        Add a filter to the query in parameters on `ad_organizational_unit` attribute
        with LIKE expression
        :param query: query to add a filter on
        :param ad_organizational_unit: ad_organizational_unit of the project to filter on
        :return: the query updated
        """
        if ad_organizational_unit:
            query = query.where(Project.ad_organizational_unit.like(f"%{ad_organizational_unit}%"))
        return query

    @classmethod
    def _filter_ci_service_account(cls, query: Select, ci_service_account: str | None = None) -> Select:
        """
        Add a filter to the query in parameters on `ci_service_account` attribute
        with LIKE expression
        :param query: query to add a filter on
        :param ci_service_account: ci_service_account of the project to filter on
        :return: the query updated
        """
        if ci_service_account:
            query = query.where(Project.ci_service_account.like(f"%{ci_service_account}%"))
        return query

    def add(
        self,
        name: str,
        suffix: str,
        description: str,
        administration_group: str,
        distribution_list: str,
        ad_organizational_unit: str,
        ci_service_account: str,
        created_by: str,
        last_updated_by: str,
        responsible_team_name: str,
        responsible_robin_name: str,
        project_type: ProjectTypeEnum,
    ) -> Project:
        """
        Create and add a project to the session / database
        Need to be committed afterward
        :param name: name of the project
        :param suffix: suffix of the project
        :param description: description of the project
        :param administration_group: Administration group
        :param distribution_list: Distribution list
        :param ad_organizational_unit: AD organizational unit
        :param ci_service_account: CI service account
        :param created_by: persoid of the project creator
        :param last_updated_by: persoid of the project last updater
        :param responsible_team_name: name of the team responsible for the project
        :param responsible_robin_name: name of the robin application responsible for the project
        :param project_type: name of the type of the project
        :return: the project created
        """
        project = Project(
            name=name,
            suffix=suffix,
            description=description,
            administration_group=administration_group,
            distribution_list=distribution_list,
            ad_organizational_unit=ad_organizational_unit,
            ci_service_account=ci_service_account,
            created_by=created_by,
            last_updated_by=last_updated_by,
            responsible_team_name=responsible_team_name,
            responsible_robin_name=responsible_robin_name,
            type=project_type,
        )
        self.session.add(project)
        return project

    def fetch(
        self,
        *,
        deleted: bool | None = None,
        name: str | None = None,
        project_type: ProjectTypeEnum | None = None,
        responsible_team_name: str | None = None,
        responsible_robin_name: str | None = None,
        suffix: str | None = None,
        administration_group: str | None = None,
        distribution_list: str | None = None,
        ad_organizational_unit: str | None = None,
        ci_service_account: str | None = None,
        params: CustomParams | None = None,
    ) -> Page | Sequence[Project]:
        """
        Fetch a list of projects from the database
        :param deleted: deletion status of the the project to filter on
        :param name: name of the project to filter on
        :param project_type: type of the project to filter on
        :param responsible_team_name:
        :param responsible_robin_name:
        :param suffix: suffix of the project to filter on
        :param administration_group: Administration group to filter on
        :param distribution_list: Distribution list to filter on
        :param ad_organizational_unit: AD organizational unit to filter on
        :param ci_service_account: CI service account to filter on
        :return: a list of projects
        """
        query = select(Project).order_by(asc(Project.id))
        # Add project name filter
        query = self._filter_name(query, name)
        # Add suffix filter
        query = self._filter_suffix(query, suffix)
        # Add administration_group filter
        query = self._filter_administration_group(query, administration_group)
        # Add distribution_list filter
        query = self._filter_distribution_list(query, distribution_list)
        # Add ad_organizational_unit filter
        query = self._filter_ad_organizational_unit(query, ad_organizational_unit)
        # Add ci_service_account filter
        query = self._filter_ci_service_account(query, ci_service_account)
        # Add filters
        query = self._add_filters(
            query,
            deleted=deleted,
            type=project_type,
            responsible_team_name=responsible_team_name,
            responsible_robin_name=responsible_robin_name,
        )

        if params and params.size is not None:
            return paginate(self.session, query, params)
        stmt = self.session.scalars(query)
        return stmt.all()

    def get(self, project_id: int) -> Project | None:
        """
        Get one project, or none, from the database
        :param project_id: id of the project
        :return: the project found, None otherwise
        """
        query = select(Project).where(Project.id == project_id)
        stmt = self.session.scalars(query)
        return stmt.one_or_none()

    def get_from_name(self, name: str) -> Project | None:
        """
        Get one project, or none, from the database, from its name
        :param name: name of the project
        :return: the project found, None otherwise
        """
        query = select(Project).where(Project.name == name)
        stmt = self.session.scalars(query)
        return stmt.one_or_none()
