"""
Module of dependencies for ArtifactHandler
"""

from collections.abc import Generator
from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from ei.cmpe.cmpe_api.dependencies.database import get_db
from ei.cmpe.cmpe_api.dependencies.handlers.artifactory import get_artifactory_handler
from ei.cmpe.cmpe_api.handlers import ArtifactArchiveHandler, ArtifactoryHandler


def get_artifact_archive_handler(
    session: Annotated[Session, Depends(get_db)],
    artifactory_handler: Annotated[ArtifactoryHandler, Depends(get_artifactory_handler)],
) -> Generator[ArtifactArchiveHandler, None, None]:
    yield ArtifactArchiveHandler(session=session, artifactory_handler=artifactory_handler)
