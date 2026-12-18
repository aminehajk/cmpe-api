"""
Module for the definition of ProjectHandler with user specific
methods and more
"""

from fastapi import HTTPException, status
from fastapi_pagination import Page
from sqlalchemy.orm import Session

from ei.cmpe.cmpe_api.handlers.project.base import BaseProjectHandler
from ei.cmpe.cmpe_api.handlers.robin import RobinApplicationHandler
from ei.cmpe.cmpe_api.handlers.team import AstroTeamHandler
from ei.cmpe.cmpe_api.lib import CustomParams
from ei.cmpe.cmpe_api.orm.crud import ProjectCRUD
from ei.cmpe.cmpe_api.orm.models import Project, RobinApplication
from ei.cmpe.cmpe_api.orm.types import ProjectTypeEnum
from ei.cmpe.cmpe_api.schemas import ProjectWrite, User


class ProjectHandler(BaseProjectHandler):
    def __init__(self, session: Session):
        super().__init__(session)
        # Other handlers used throughout the handler
        self.astro_team_handler = AstroTeamHandler(session)
        self.robin_application_handler = RobinApplicationHandler(session)

    def check_if_team_responsible(self, teams: list[str], responsible_team_name: str) -> None:
        """
        Check if the team passed in parameters is saved in database, and responsible
        :param teams: list of team to which belongs the user
        :param responsible_team_name: name of the responsible team
        :raises HTTPException: with 404 code if the responsible team is not found
        :raises HTTPException: with 403 code if no team in `teams` is `responsible_team_name`
        """
        _ = self.astro_team_handler.get_in_db(responsible_team_name)
        if responsible_team_name not in teams:  # is user a member of responsible team
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN, detail="User is not a member of the project responsible team."
            )

    @classmethod
    def check_responsible_team(cls, project: Project, teams: list[str]) -> Project:
        """
        Check if the project passed in parameters has any team from the list as responsible team
        :param project: project to check
        :param teams: list of teams
        :raises: HTTPException with 403 code if the project responsible team doesn't match any of the user teams
        :return: the project
        """
        if project.responsible_team_name not in teams:  # is user a member of responsible team
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN, detail="User is not a member of the project responsible team."
            )
        return project

    def check_user_allowed_project(self, user: User, project: Project) -> Project:
        """
        Check if the user is allowed to have read or write access to the project
        :param user: user to check
        :param project: project to check
        :raises: HTTPException with 403 code if the project owner team doesn't match any of the user teams
        :raises: HTTPException with 403 code if the project responsible team doesn't match any of the user teams
        :raises: HTTPException with 406 code if the project is deleted
        :return: the project checked
        """
        # Check if the user has access to the project
        project = self.check_responsible_team(project, user.teams)
        # Check the deletion status of the project
        project = self.check_project_deletion_status(project)
        return project

    def check_user_responsible_robins(self, teams: list[str], robin_application_name: str) -> RobinApplication:
        """
        Check if `responsible_robin_name` is a robin code under user's team responsibility.
        :param teams: teams of the user
        :param robin_application_name: robin application on which to check responsibility
        :raises HTTPException: with 404 code if the robin application doesn't exist
        :raises HTTPException: with 403 code if no team of the user (`teams`) match the robin
        application responsible team
        :return: the robin application found and checked
        """
        # Check if the robin application exists
        robin_application = self.robin_application_handler.get_in_db(robin_application_name)
        # Check if the robin application astro team match any of the teams
        robin_application = self.robin_application_handler.check_astro_teams(robin_application, teams)
        return robin_application

    @classmethod
    def check_project_is_linked_to_robin(cls, project: Project, teams: list[str]) -> Project:
        """
        Check if a project is linked to a robin application code which is under user's team responsibility.
        :param project: project to check
        :param teams: teams of the user
        :raises HTTPException: with 404 code if the project is not found
        :raises HTTPException: with 403 code if no team is responsible of the project
        :raises HTTPException: with 403 code if the team is not responsible of the robin application of the project
        :return: the project found and checked
        """
        if project.responsible_robin.astro_team_name not in teams:
            raise HTTPException(
                status.HTTP_403_FORBIDDEN,
                detail="Your team is not responsible of the robin application of the project.",
            )

        return project

    def create_project(self, project: ProjectWrite, user: User) -> Project:
        """
        Create a project for the user passed in parameters
        :param project: Pydantic schema representing a project
        :param user: Pydantic schema representing a user
        :raises: HTTPException with 404 code if the responsible team of the project doesn't exist
        :raises: HTTPException with 403 code if no user's team match the responsible team of the project
        :raises HTTPException: with 404 code if the robin application of the project doesn't exist
        :raises HTTPException: with 403 code if no user's team match the robin application responsible
        team of the project
        :return: the project created
        """
        teams = user.teams
        # Check if the user is responsible of the team
        self.check_if_team_responsible(teams, project.responsible_team_name)
        # Check if any user's team is responsible of the robin application
        self.check_user_responsible_robins(teams, project.responsible_robin_name)

        return super().create_in_db(project, user)

    def delete_project(self, project_id: int, user: User) -> None:
        """
        Update deletion status of a user project from the database
        !!! the project is not deleted, its "deleted" attribute is set to True
        :param project_id: id of the project to delete
        :param user: user making the query
        :raises HTTPException: with 404 code if the project is not found
        :raises HTTPException: with 403 code if the project teams (owner team name, responsible team name)
        don't match any the user teams
        :raises HTTPException: with 406 code if the project is deleted
        """
        project = self.get_project(user, project_id)
        project.deleted = True
        self.session.commit()

    def fetch(
        self,
        params: CustomParams,
        user: User,
        name: str | None = None,
        suffix: str | None = None,
        administration_group: str | None = None,
        distribution_list: str | None = None,
        ad_organizational_unit: str | None = None,
        ci_service_account: str | None = None,
        responsible_robin_name: str | None = None,
        project_type: ProjectTypeEnum | None = None,
        deleted: bool = False,
        sort_by: str | None = None,
    ) -> Page[Project] | list[Project]:
        """
        Fetch user projects with additional and optional filters
        :param user:
        :param name: name of the project to filter on
        :param responsible_robin_name: name of the robin application responsible of the project to filter on
        :param responsible_team_name: name of the responsible team to filter on
        :param suffix: suffix of the project to filter on
        :param administration_group: Administration group to filter on
        :param distribution_list: Distribution list to filter on
        :param ad_organizational_unit: AD organizational unit to filter on
        :param ci_service_account: CI service account to filter on
        :param project_type: type of the project to filter on
        :param deleted: deletion status of filter on, default to False
        :return:
        """
        projects: set[Project] = set()

        for team in user.teams:
            user_projects = ProjectCRUD(self.session).fetch(
                name=name,
                suffix=suffix,
                administration_group=administration_group,
                distribution_list=distribution_list,
                ad_organizational_unit=ad_organizational_unit,
                ci_service_account=ci_service_account,
                responsible_team_name=team,
                responsible_robin_name=responsible_robin_name,
                project_type=project_type,
                deleted=deleted,
            )
            projects = projects.union(user_projects)  # type: ignore[arg-type]
        projects_list = list(projects)

        if sort_by is None or sort_by == "id":
            projects_list.sort(key=lambda p: p.id)

        if params.size is None:
            return projects_list

        # Apply manual pagination using slicing
        start = (params.page - 1) * params.size
        end = start + params.size
        paginated_services = projects_list[start:end]

        # Return as a Page object (or a dict if needed)
        return Page.create(paginated_services, total=len(projects_list), params=params)

    def get_project(self, user: User, project_id: int) -> Project:
        """
        Get a specific user project
        :param user: user to get the project from
        :param project_id: id of the project
        :raises HTTPException: with 404 code if the project is not found
        :raises HTTPException: with 403 code if the project teams (owner team name, responsible team name)
        don't match any the user teams
        :raises HTTPException: with 406 code if the project is deleted
        :return: the user project found
        """
        # Check if the project exists
        project = self.get_in_db(project_id)
        # Check if the user has access to the project
        project = self.check_user_allowed_project(user, project)
        return project

    def update_project(self, project_id: int, project: ProjectWrite, user: User) -> Project:
        """
        Update an user project from the database
        :param project_id: id of the project to update
        :param project: Pydantic schema representing a project
        :param user: user making the request
        :raises HTTPException: with 404 code if the project is not found
        :raises HTTPException: with 403 code if the project teams (owner team name, responsible team name)
        don't match any the user teams
        :raises HTTPException: with 406 code if the project is deleted
        :return: the project updated
        """
        _ = self.get_project(user, project_id)
        # Pass to AdminProjectHandler
        return self.update_in_db(project_id, project, user)
