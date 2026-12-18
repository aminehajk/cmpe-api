"""
Module of dependencies for RobinApplicationHandler
"""

from collections.abc import Generator
from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from ei.cmpe.cmpe_api.dependencies.database import get_db
from ei.cmpe.cmpe_api.handlers import RobinApplicationHandler


def get_robin_application_handler(
    session: Annotated[Session, Depends(get_db)],
) -> Generator[RobinApplicationHandler, None, None]:
    yield RobinApplicationHandler(session)
