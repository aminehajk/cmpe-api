"""
Module of dependencies for PlanHandler
"""

from collections.abc import Generator
from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from ei.cmpe.cmpe_api.dependencies.database import get_db
from ei.cmpe.cmpe_api.dependencies.handlers.project import get_project_handler
from ei.cmpe.cmpe_api.dependencies.handlers.service import get_service_handler
from ei.cmpe.cmpe_api.handlers import PlanHandler, ProjectHandler, ServiceHandler


def get_plan_handler(
    session: Annotated[Session, Depends(get_db)],
    project_handler: Annotated[ProjectHandler, Depends(get_project_handler)],
    service_handler: Annotated[ServiceHandler, Depends(get_service_handler)],
) -> Generator[PlanHandler, None, None]:
    yield PlanHandler(session=session, project_handler=project_handler, service_handler=service_handler)
