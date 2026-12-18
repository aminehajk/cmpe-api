"""
Module for the definition of PlanHandler

PlanHandler is used for the processing of user data related to Plan.
This is merely only database actions
"""

from collections.abc import Sequence

from fastapi_pagination import Page
from sqlalchemy.orm import Session

from ei.cmpe.cmpe_api.handlers.generic import DatabaseHandler
from ei.cmpe.cmpe_api.handlers.project import ProjectHandler
from ei.cmpe.cmpe_api.handlers.service import ServiceHandler
from ei.cmpe.cmpe_api.lib import CustomParams
from ei.cmpe.cmpe_api.orm.crud import PlanCRUD
from ei.cmpe.cmpe_api.orm.models import Plan, PlanService
from ei.cmpe.cmpe_api.schemas import PlanServiceWrite, PlanWrite
from ei.cmpe.cmpe_api.static import PLAN_NOT_FOUND, PROJECT_PLAN_NOT_DEFINED


class BasePlanHandler(DatabaseHandler):
    def __init__(self, session: Session, project_handler: ProjectHandler, service_handler: ServiceHandler):
        super().__init__(session)
        # Crud used throughout the handler
        self.crud = PlanCRUD(self.session)
        # Handler used throughout the handler
        self.project_handler = project_handler
        self.service_handler = service_handler

    def create_from_project(self, project_id: int, payload: list[PlanServiceWrite]) -> Plan:
        """
        Create a plan for a project, from the database
        :param project_id: id of the project to create its plan
        :param payload: list of plan service (service and its count) to plan
        :raises HTTPException: with 404 if no project is found
        :raises HTTPException: with 406 code if the project is deleted
        :return: the plan created
        """
        # Get Project
        project = self.project_handler.get_in_db(project_id=project_id)
        # Check Project Deletion status
        project = self.project_handler.check_project_deletion_status(project=project)

        # Create plan
        plan = Plan(project_id=project.id)

        # Build PlanService
        plan_services = []
        for ps in payload:
            # Check service
            _ = self.service_handler.get_in_db(ps.id)

            plan_service = PlanService(service_id=ps.id, count=ps.count)
            plan_services.append(plan_service)
        plan.services = plan_services

        self.session.add(plan)
        self.session.commit()
        return plan

    def create_in_db(self, payload: PlanWrite) -> Plan:  # type: ignore[override]
        """
        Create a new plan in the database
        :param payload: Pydantic schema representing a plan
        :raises HTTPException: with 404 code if the project does not exist
        :raises HTTPException: with 406 code if the plan already exists
        :return: the plan created
        """
        # Check if the project exist
        _ = self.project_handler.get_in_db(payload.project_id)
        plan = self.crud.add(project_id=payload.project_id)
        self.crud.commit()
        return plan

    def delete_in_db(self, plan_id: int) -> None:
        """
        Delete a plan of from the database
        :param plan_id: id of the plan to delete
        :raises HTTPException: with 404 code if plan not found
        """
        plan = self.get_in_db(plan_id)
        self.raise_not_found(entity=plan, message=PLAN_NOT_FOUND)
        self.crud.delete(plan)
        self.crud.commit()

    def fetch_in_db(self, project_id: int | None = None, params: CustomParams | None = None) -> Page | Sequence[Plan]:
        """
        Get plans from the database
        :return: list of plans
        """
        return self.crud.fetch(project_id, params)

    def fetch_from_project(self, project_id: int) -> Sequence[Plan]:
        """
        Fetch all plans of a project
        :param project_id: id of the project to get its plan
        :raises HTTPException: with 404 code if no project is found
        :raises HTTPException: with 404 code if no plan is found
        """
        project = self.project_handler.get_in_db(project_id)
        self.raise_not_found(entity=project.plans, message=PROJECT_PLAN_NOT_DEFINED)
        return project.plans

    def get_in_db(self, plan_id: int) -> Plan:
        """
        Get one plan from the database
        :param plan_id: id of the plan to get
        :raises HTTPException: with 404 if no plan is found
        :return: the plan found
        """
        plan = self.crud.get(plan_id)
        self.raise_not_found(entity=plan, message=PLAN_NOT_FOUND)
        return plan  # type: ignore[return-value]
