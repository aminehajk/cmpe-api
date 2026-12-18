"""
Module of dependencies for AstroTeamHandler
"""

from collections.abc import Generator
from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from ei.cmpe.cmpe_api.dependencies.connectors import get_astro_connector
from ei.cmpe.cmpe_api.dependencies.database import get_db
from ei.cmpe.cmpe_api.handlers.astro import AstroHandler
from ei.cmpe.cmpe_api.handlers.team import AstroTeamHandler
from ei.cmpe.cmpe_api.lib import AstroConnector


def get_astro_handler(
    astro_connector: Annotated[AstroConnector, Depends(get_astro_connector)],
    session: Annotated[Session, Depends(get_db)],
) -> Generator[AstroHandler, None, None]:
    yield AstroHandler(astro_connector, session)


def get_astro_team_handler(session: Annotated[Session, Depends(get_db)]) -> Generator[AstroTeamHandler, None, None]:
    yield AstroTeamHandler(session)
