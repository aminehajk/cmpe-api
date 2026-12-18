"""
Module for the definition of a basic ProjectHandler. It is only and mainly used
for database operations.

For more check project.py, below.
"""

from collections.abc import Sequence
from datetime import UTC, datetime

from fastapi import HTTPException, status
from fastapi_pagination import Page
from sqlalchemy.orm import Session

from ei.cmpe.cmpe_api.handlers.generic import DatabaseHandler
from ei.cmpe.cmpe_api.handlers.robin import RobinApplicationHandler
from ei.cmpe.cmpe_api.handlers.team import AstroTeamHandler
from ei.cmpe.cmpe_api.lib import CustomParams
from ei.cmpe.cmpe_api.orm.crud import ProjectCRUD
from ei.cmpe.cmpe_api.orm.models import Project
from ei.cmpe.cmpe_api.schemas import ProjectWrite, User
from ei.cmpe.cmpe_api.utils import build_project_name


class BaseProjectHandler(DatabaseHandler):
    def __init__(self, session: Session):
        super().__init__(session)
        self.crud = ProjectCRUD(session)

    @classmethod
    def check_project_deletion_status(cls, project: Project) -> Project:
        """
        Check if the project passed in parameters is deleted
        :param project: the project to check
        :raises HTTPException: with 406 code if the project is deleted
        :return: the project
        """
        if project.deleted:
            raise HTTPException(status_code=status.HTTP_406_NOT_ACCEPTABLE, detail="Project deleted.")
        return project

    @classmethod
    def check_project_responsible_team(cls, project: Project, team: str) -> Project:
        """
        Check if the project responsible team match the team passed in parameters
        :param project: project to check
        :param team: name of the responsible team
        :raises HTTPException: with 403 code if the project responsible team doesn't match the team
        :return: the project
        """
        if project.responsible_team_name != team:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN, detail="Team doesn't match the project responsible team."
            )
        return project

    @classmethod
    def check_project_responsible_teams(cls, project: Project, teams: list[str]) -> Project:
        """
        Check if the project responsible team match any of the teams passed in parameters
        :param project: project to check
        :param teams: list of teams
        :raises HTTPException: with 403 code if no team in `teams` is `responsible_team_name`
        :return: the project
        """
        if project.responsible_team_name not in teams:  # is user a member of responsible team
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN, detail="No teams is member of the project responsible team."
            )
        return project

    def create_in_db(self, data: ProjectWrite, user: User) -> Project:  # type: ignore[override]
        """
        Create a new project from user / admin input
        :param data: Pydantic schema representing a project
        :raises HTTPException: with 406 code if the project already exists
        :return: the project created
        """
        project_name = build_project_name(
            data.type,
            data.responsible_team_name,
            data.responsible_robin_name,
            data.suffix,
        )

        # Check if the teams are saved in database
        astro_team_handler = AstroTeamHandler(self.session)
        astro_team_handler.get_in_db(data.responsible_team_name)

        # Check if the robin applications are saved in database
        robin_application_handler = RobinApplicationHandler(self.session)
        _ = robin_application_handler.get_in_db(data.responsible_robin_name)

        existing = self.crud.get_from_name(project_name)
        if existing and not existing.deleted:
            raise HTTPException(status_code=status.HTTP_406_NOT_ACCEPTABLE, detail="Project name already exists")

        project = self.crud.add(
            name=project_name,
            suffix=data.suffix,
            description=data.description,
            administration_group=data.administration_group,
            distribution_list=data.distribution_list,
            ad_organizational_unit=data.ad_organizational_unit,
            ci_service_account=data.ci_service_account,
            created_by=user.persoid,
            last_updated_by=user.persoid,
            responsible_team_name=data.responsible_team_name,
            responsible_robin_name=data.responsible_robin_name,
            project_type=data.type,
        )
        self.session.commit()
        return project

    def delete_in_db(self, project_id: int) -> None:
        """
        Delete a project from the database
        :param project_id: id of the project to delete
        :raises HTTPException: with 404 code if project not found
        """
        project = self.get_in_db(project_id)
        self.crud.delete(project)
        self.session.commit()

    def fetch_in_db(self, params: CustomParams | None = None) -> Page | Sequence[Project]:
        """
        Fetch projects from the database
        :param params: CustomParams object containing page_size and page_number.
        :return: A page of Projects.
        """
        return self.crud.fetch(params=params)

    def get_in_db(self, project_id: int) -> Project:
        """
        Get one project from the database
        :param project_id: id of the project to fetch
        :raises HTTPException: with 404 if no project is found
        :return: a project
        """
        project = self.crud.get(project_id)
        if not project:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found.")
        return project

    def update_last_user(self, project_id: int, user: User) -> None:
        """
        Method not used yet
        update last_updated_by variable
        :param project_id: id of the project to update
        :param user: user who updated the project
        :raises HTTPException: with 404 code if project not found
        """
        project = self.get_in_db(project_id)
        project.last_updated_by = user.persoid
        self.session.commit()

    def update_in_db(self, project_id: int, data: ProjectWrite, user: User) -> Project:  # type: ignore[override]
        """
        Update a project in the database
        :param project_id: id of the project to update
        :param data: Pydantic schema representing a project
        :raises: HTTPException: with 404 code if no project is found
        :raises: HTTPException: with 406 code if the project found is marked as deleted
        :return: the project updated
        """
        # Check if the project exists
        project = self.get_in_db(project_id)
        # Check if the project is deleted
        project = self.check_project_deletion_status(project)

        project_name = build_project_name(
            data.type, data.responsible_team_name, data.responsible_robin_name, data.suffix
        )

        if project_name != project.name and self.crud.get_from_name(project_name):
            raise HTTPException(status_code=status.HTTP_406_NOT_ACCEPTABLE, detail="Project name already exists")

        project.name = project_name
        project.suffix = data.suffix
        project.description = data.description
        project.administration_group = data.administration_group
        project.distribution_list = data.distribution_list
        project.ad_organizational_unit = data.ad_organizational_unit
        project.ci_service_account = data.ci_service_account
        project.updated_at = datetime.now(UTC)
        project.last_updated_by = user.persoid
        project.responsible_team_name = data.responsible_team_name
        project.responsible_robin_name = data.responsible_robin_name
        project.type = data.type

        self.session.commit()
        return project
