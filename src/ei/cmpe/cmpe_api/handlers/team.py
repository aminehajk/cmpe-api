"""
Module of the definition of AstroTeamHandler, used for the user
interaction with AstroTeam models
"""

from collections.abc import Sequence

from fastapi import HTTPException, status
from fastapi_pagination import Page
from sqlalchemy.orm import Session

from ei.cmpe.cmpe_api.handlers.generic import DatabaseHandler
from ei.cmpe.cmpe_api.lib import CustomParams
from ei.cmpe.cmpe_api.orm.crud import AstroTeamCRUD
from ei.cmpe.cmpe_api.orm.models import AstroTeam
from ei.cmpe.cmpe_api.schemas import AstroTeamWrite


class AstroTeamHandler(DatabaseHandler):
    """
    Handle processing of data for the AstroTeam model
    """

    def __init__(self, session: Session):
        super().__init__(session)
        self.crud = AstroTeamCRUD(self.session)

    def create_in_db(self, data: AstroTeamWrite) -> AstroTeam:  # type: ignore[override]
        """
        Add a new Astro team into the database
        :param data: Pydantic schema representing an Astro team
        :raises HTTPException: with 406 code if the Astro team already exists
        :return: the Astro team created
        """
        if self.crud.get(data.name):
            raise HTTPException(status_code=status.HTTP_406_NOT_ACCEPTABLE, detail="Astro team already exists")
        astro_team = self.crud.add(data.name)
        self.session.commit()
        return astro_team

    def delete_in_db(self, name: str) -> None:
        """
        Delete an Astro team from the database
        :param name: name of the Astro team to delete
        :raises: HTTPException with 404 code if Astro team not found
        """
        team = self.get_in_db(name)
        self.crud.delete(team)
        self.session.commit()

    def fetch_in_db(self, params: CustomParams | None = None) -> Page | Sequence[AstroTeam]:
        """
        Fetch Astro teams from the database
        :return: list of Astro teams
        """
        return self.crud.fetch(params)

    def fetch_for_teams(self, teams: list[str], params: CustomParams | None = None) -> Page | Sequence[AstroTeam]:
        """
        Fetch Astro teams whose name is in the given list.
        :return: filtered list of Astro teams
        """
        return self.crud.fetch_by_teams(teams=teams, params=params)

    def get_in_db(self, astro_team_name: str) -> AstroTeam:
        """
        Get one Astro team from the database
        :raises HTTPException: with 404 if no Astro team is found
        :return: an Astro team
        """
        team = self.crud.get(astro_team_name)
        if not team:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Astro team not found.")
        return team

    def update_in_db(self, astro_team_name: str, data: AstroTeamWrite) -> AstroTeam:  # type: ignore[override]
        """
        Update an Astro team in the database
        :param astro_team_name: name of the Astro team to update
        :param data: Pydantic schema representing an Astro team
        :raises HTTPException: with 404 code if no Astro team is found
        :raises HTTPException: with 406 code if the Astro team already exists
        :return: the Astro team updated
        """
        astro_team = self.get_in_db(astro_team_name)

        if astro_team.name != data.name and self.crud.get(data.name):
            raise HTTPException(status_code=status.HTTP_406_NOT_ACCEPTABLE, detail="Astro team already exists")

        astro_team.name = data.name

        self.session.commit()
        return astro_team
