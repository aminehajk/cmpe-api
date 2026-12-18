"""
Module of the definition of RobinApplicationHandler, used for the user
interaction with RobinApplication models
"""

from collections.abc import Sequence

from fastapi import HTTPException, status
from fastapi_pagination import Page
from sqlalchemy.orm import Session

from ei.cmpe.cmpe_api.handlers.generic import DatabaseHandler
from ei.cmpe.cmpe_api.handlers.team import AstroTeamHandler
from ei.cmpe.cmpe_api.lib import CustomParams
from ei.cmpe.cmpe_api.orm.crud import RobinApplicationCRUD
from ei.cmpe.cmpe_api.orm.models import RobinApplication
from ei.cmpe.cmpe_api.schemas import RobinWrite


class RobinApplicationHandler(DatabaseHandler):
    """
    Handle processing of data for the RobinApplication model
    """

    def __init__(self, session: Session):
        super().__init__(session)
        self.crud = RobinApplicationCRUD(self.session)
        self.astro_handler = AstroTeamHandler(self.session)

    @classmethod
    def check_astro_team(cls, robin_application: RobinApplication, team: str) -> RobinApplication:
        """
        Check if the project astro team match the team passed in parameters
        :param robin_application: robin application to check
        :param team: team to check
        :raises HTTPException: with 403 code if the robin application astro team doesn't match the team
        :return: the robin application
        """
        if robin_application.astro_team_name != team:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="The robin application is not under the team responsibility.",
            )
        return robin_application

    @classmethod
    def check_astro_teams(cls, robin_application: RobinApplication, teams: list[str]) -> RobinApplication:
        """
        Check if the project astro team match any of the teams passed in parameters
        :param robin_application: robin application to check
        :param teams: teams to check
        :raises HTTPException: with 403 code if the robin application astro team doesn't match any of the team
        :return: the robin application
        """
        if robin_application.astro_team_name not in teams:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="The robin application is not under any teams responsibility.",
            )
        return robin_application

    def create_in_db(self, data: RobinWrite) -> RobinApplication:  # type: ignore[override]
        """
        Create a new Robin application into the database
        :param data: Pydantic schema representing a Robin application
        :raises: HTTPException with 406 code if the Robin application already exists
        :raises: HTTPException with 404 code if the Astro team is not found
        :return: the Robin application created
        """
        if self.crud.get(data.name):
            raise HTTPException(status_code=status.HTTP_406_NOT_ACCEPTABLE, detail="Robin application already exists")

        _ = self.astro_handler.get_in_db(data.astro_team_name)

        robin_application = self.crud.add(
            name=data.name, description=data.description, astro_team_name=data.astro_team_name
        )
        self.session.commit()
        return robin_application

    def delete_in_db(self, name: str) -> None:
        """
        Delete one Robin application from the database
        :param name: code / name of the Robin Application
        :raises: HTTPException with 404 code if the Robin application is not found
        """
        robin_db = self.get_in_db(name)
        self.crud.delete(robin_db)
        self.session.commit()

    def fetch_in_db(
        self, team: str | None = None, params: CustomParams | None = None
    ) -> Page | Sequence[RobinApplication]:
        """
        Get Robin applications from the database
        :return: list of applications
        """
        return RobinApplicationCRUD(self.session).fetch(astro_team_name=team, params=params)

    def fetch_in_db_for_teams(
        self, teams: list[str], params: CustomParams | None = None
    ) -> Page | Sequence[RobinApplication]:
        """
        Get Robin applications for a list of teams (member team + managed sub-teams).
        :param teams: list of astro team codes
        :return: list of robin applications across all given teams
        """
        return RobinApplicationCRUD(self.session).fetch_by_teams(teams=teams, params=params)

    def get_in_db(self, name: str) -> RobinApplication:
        """
        Get one Robin application from the database
        :param name: name of the Robin application to get
        :raises HTTPException: with 404 if no Robin application is found
        :return: a Robin application
        """
        robin_application = self.crud.get(name)
        if not robin_application:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Robin application not found.")
        return robin_application

    def update_in_db(self, name: str, data: RobinWrite) -> RobinApplication:  # type: ignore[override]
        """
        Update one Robin application from the database
        :param name: name of the Robin application to update
        :param data: Pydantic schema representing a Robin application
        :raises: HTTPException with 404 code if no Robin application is found
        :raises: HTTPException with 404 code if no Astro team is found
        :return: the Robin application updated
        """
        robin_application = self.get_in_db(name)

        if robin_application.name != data.name and self.crud.get(data.name):
            raise HTTPException(status_code=status.HTTP_406_NOT_ACCEPTABLE, detail="Robin application already exists")

        _ = self.astro_handler.get_in_db(data.astro_team_name)

        robin_application.name = data.name
        robin_application.description = data.description
        robin_application.astro_team_name = data.astro_team_name

        self.session.commit()
        return robin_application
