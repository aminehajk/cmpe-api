"""
Definition the CRUD class for the model PlanService
"""

from collections.abc import Sequence

from sqlalchemy import asc, select

from ei.cmpe.cmpe_api.orm.crud.generic import CRUD
from ei.cmpe.cmpe_api.orm.models import PlanService


class PlanServiceCRUD(CRUD[PlanService]):
    def add(self, plan_id: int, service_id: int, count: int) -> PlanService:
        """
        Create and add an entity PlanService to the session / database
        Need to be committed afterward
        :param plan_id: id of the plan
        :param service_id: id of the service
        :param count: amount of this service in the plan
        :return: the entity Plan created
        """
        plan_service = PlanService(plan_id=plan_id, service_id=service_id, count=count)
        self.session.add(plan_service)
        return plan_service

    def fetch(self, plan_id: int | None = None, service_id: int | None = None) -> Sequence[PlanService]:
        """
        Fetch a list of entities PlanService from the database
        :param plan_id: id of the plan to filter on
        :param service_id: id of the service to filter on
        :return: a list of entities PlanService
        """
        query = select(PlanService).order_by(asc(PlanService.plan_id))
        query = self._add_filters(query, plan_id=plan_id, service_id=service_id)
        stmt = self.session.scalars(query)
        return stmt.all()

    def get(self, plan_id: int, service_id: int) -> PlanService | None:
        """
        Get one entity PlanService, or none, from the database
        :param plan_id: id of the plan
        :param service_id: id of the service
        :return: the entity PlanService found, None otherwise
        """
        query = select(PlanService)
        query = self._add_filters(query, plan_id=plan_id, service_id=service_id)
        stmt = self.session.scalars(query)
        return stmt.one_or_none()
