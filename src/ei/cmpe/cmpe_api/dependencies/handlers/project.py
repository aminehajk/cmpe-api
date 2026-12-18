"""
Module of dependencies for ProjectHandler
"""

from collections.abc import Generator
from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from ei.cmpe.cmpe_api.dependencies.database import get_db
from ei.cmpe.cmpe_api.handlers import ProjectHandler


def get_project_handler(session: Annotated[Session, Depends(get_db)]) -> Generator[ProjectHandler, None, None]:
    yield ProjectHandler(session)
