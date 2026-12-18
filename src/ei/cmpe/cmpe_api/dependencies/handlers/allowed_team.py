"""
Module of dependencies for AllowedTeamHandler
"""

from collections.abc import Generator
from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from ei.cmpe.cmpe_api.dependencies.database import get_db
from ei.cmpe.cmpe_api.handlers import AllowedTeamHandler


def get_allowed_team_handler(session: Annotated[Session, Depends(get_db)]) -> Generator[AllowedTeamHandler, None, None]:
    yield AllowedTeamHandler(session)
