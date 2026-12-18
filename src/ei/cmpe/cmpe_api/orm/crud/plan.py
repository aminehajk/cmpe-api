"""
Definition the CRUD class for the model Plan
"""

from collections.abc import Sequence

from fastapi_pagination import Page
from fastapi_pagination.ext.sqlalchemy import paginate
from sqlalchemy import asc, select

from ei.cmpe.cmpe_api.lib import CustomParams
from ei.cmpe.cmpe_api.orm.crud.generic import CRUD
from ei.cmpe.cmpe_api.orm.models import Plan


class PlanCRUD(CRUD[Plan]):
    def add(self, project_id: int) -> Plan:
        """
        Create and add an entity Plan to the session / database
        Need to be committed afterward
        :param project_id: id of the project
        :return: the entity Plan created
        """
        plan = Plan(project_id=project_id)
        self.session.add(plan)
        return plan

    def fetch(self, project_id: int | None = None, params: CustomParams | None = None) -> Page | Sequence[Plan]:
        """
        If project_id
            Fetch a list of entities Plan of a project from the database
        else
            Fetch a list of entities Plan from the database
        :param project_id: ID of the project to filter plans by (optional).
        :param params: Pagination parameters (optional).
        :return: a list of entities Plan
        """
        query = select(Plan).order_by(asc(Plan.id))
        # Filter by project_id if provided
        if project_id:
            query = query.where(Plan.project_id == project_id)
        if params and params.size is not None:
            return paginate(self.session, query, params)
        stmt = self.session.scalars(query)
        return stmt.all()

    def get(self, plan_id: int) -> Plan | None:
        """
        Get one entity Plan, or none, from the database
        :param plan_id: id of the plan
        :return: the entity Plan found, None otherwise
        """
        query = select(Plan)
        query = self._add_filters(query, id=plan_id)
        stmt = self.session.scalars(query)
        return stmt.one_or_none()
