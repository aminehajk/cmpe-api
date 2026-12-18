"""
Module of dependencies for ServiceHandler dependencies
"""

from collections.abc import Generator
from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from ei.cmpe.cmpe_api.dependencies.database import get_db
from ei.cmpe.cmpe_api.dependencies.handlers.artifactory import get_artifactory_handler
from ei.cmpe.cmpe_api.handlers import ArtifactoryHandler, ServiceHandler


def get_service_handler(
    session: Annotated[Session, Depends(get_db)],
    artifactory_handler: Annotated[ArtifactoryHandler, Depends(get_artifactory_handler)],
) -> Generator[ServiceHandler, None, None]:
    yield ServiceHandler(session=session, artifactory_handler=artifactory_handler)
