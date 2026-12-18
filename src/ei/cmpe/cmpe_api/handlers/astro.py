"""
Module for the handling of Astro request to get user data
"""

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from ei.cmpe.cmpe_api.handlers.allowed_team import AllowedTeamHandler
from ei.cmpe.cmpe_api.lib import AstroConnector
from ei.cmpe.cmpe_api.lib.astro import AstroUser


class AstroHandler:
    """
    Handler of Astro
    """

    def __init__(self, astro_connector: AstroConnector, session: Session):
        self.astro_connector = astro_connector
        self.allowed_team_handler = AllowedTeamHandler(session)

    def get_user(self, persoid: str) -> AstroUser:  # Used as a dependency
        """
        Get an Astro User from username
        :param username: User extracted from JWT
        :return: the AstroUser corresponding
        """
        if not persoid:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No user given, something bad happened")

        return self.astro_connector.get_user(persoid)
