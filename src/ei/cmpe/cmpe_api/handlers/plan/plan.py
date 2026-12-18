"""
Module for the definition of PlanHandler

PlanHandler is used for the processing of user data related to Plan.
This is merely only database actions
"""

from ei.cmpe.cmpe_api.handlers.plan.base import BasePlanHandler
from ei.cmpe.cmpe_api.orm.models import Plan
from ei.cmpe.cmpe_api.schemas import PlanServiceWrite, User


class PlanHandler(BasePlanHandler):
    def create_by_user(self, project_id: int, payload: list[PlanServiceWrite], user: User) -> Plan:
        """
        Create a plan for a project, launch by a user
        :param project_id: id of the project to create its plan
        :param payload: list of plan service (service and its count) to plan
        :param user: the user making the query
        :raises HTTPException: with 404 if no project is found
        :raises HTTPException: with 406 code if the project is deleted
        :raises HTTPException: with 403 code if the project teams (owner team name, responsible team name)
        don't match any the user teams
        :return: the plan created
        """
        _ = self.project_handler.get_project(user=user, project_id=project_id)
        return self.create_from_project(project_id=project_id, payload=payload)

    def delete_by_user(self, plan_id: int, user: User) -> None:
        """
        Delete a plan of a project from the database
        :param project_id: id of the project for which to delete the plan
        :param user: user making the query
        :raises HTTPException: with 404 code if no project is found
        :raises HTTPException: with 404 code if no plan is found
        :raises HTTPException: with 403 code if the project teams (owner team name, responsible team name)
        don't match any the user teams
        """
        _ = self.get_by_user(plan_id, user)
        self.delete_in_db(plan_id)

    def get_by_user(self, plan_id: int, user: User) -> Plan:
        """
        Get the plan of a project, by a user
        :param project_id: id of the project to get its plan
        :param user: the user making the query
        :raises HTTPException: with 404 code if no project is found
        :raises HTTPException: with 404 code if no plan is found
        :raises HTTPException: with 403 code if the project teams (owner team name, responsible team name)
        don't match any the user teams
        """
        plan = self.get_in_db(plan_id)
        _ = self.project_handler.get_project(user=user, project_id=plan.project_id)
        return plan
