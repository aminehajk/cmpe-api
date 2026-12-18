"""
The AllowedTeamHandler class handle the various processing that the application
might need on the AllowedTeam model
"""

from collections.abc import Sequence

from fastapi import HTTPException, status
from fastapi_pagination import Page
from sqlalchemy.orm import Session

from ei.cmpe.cmpe_api.handlers.generic import DatabaseHandler
from ei.cmpe.cmpe_api.lib import CustomParams
from ei.cmpe.cmpe_api.orm.crud import AllowedTeamCRUD
from ei.cmpe.cmpe_api.orm.models import AllowedTeam
from ei.cmpe.cmpe_api.schemas import AllowedTeamWrite


class AllowedTeamHandler(DatabaseHandler):
    def __init__(self, session: Session):
        super().__init__(session)
        self.crud = AllowedTeamCRUD(self.session)

    def create_in_db(self, data: AllowedTeamWrite) -> AllowedTeam:  # type: ignore[override]
        """
        Add a new allowed team into the database
        :param data: Pydantic schema representing an allowed team
        :raises HTTPException: with 406 code if the allowed team already exists
        :return: the allowed team created
        """
        if self.crud.get(data.code):
            raise HTTPException(status_code=status.HTTP_406_NOT_ACCEPTABLE, detail="Allowed team already exists")
        allowed_team = self.crud.add(data.code)
        self.session.commit()
        return allowed_team

    def delete_in_db(self, code: str) -> None:
        """
        Delete an allowed team from the database
        :param code: code of the allowed team to delete
        :raises: HTTPException with 404 code if allowed team not found
        """
        allowed_team = self.get_in_db(code)
        self.crud.delete(allowed_team)
        self.session.commit()

    def fetch_in_db(self, params: CustomParams | None = None) -> Page | Sequence[AllowedTeam]:
        """
        Fetch allowed teams from the database
        :param params: CustomParams object containing page_size and page_number.
        :return: A page of allowed teams.
        """
        return self.crud.fetch(params)

    def get_in_db(self, code: str) -> AllowedTeam:
        """
        Get one allowed team from the database
        :raises HTTPException: with 404 if no allowed team is found
        :return: an allowed team
        """
        allowed_team = self.crud.get(code)
        if not allowed_team:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Allowed team not found.")
        return allowed_team
