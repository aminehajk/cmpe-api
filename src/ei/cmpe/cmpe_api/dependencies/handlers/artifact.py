"""
Module of dependencies for ArtifactHandler
"""

from collections.abc import Generator
from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from ei.cmpe.cmpe_api.dependencies.database import get_db
from ei.cmpe.cmpe_api.dependencies.handlers.artifact_archive import get_artifact_archive_handler
from ei.cmpe.cmpe_api.dependencies.handlers.artifactory import get_artifactory_handler
from ei.cmpe.cmpe_api.dependencies.handlers.plan import get_plan_handler
from ei.cmpe.cmpe_api.handlers import ArtifactArchiveHandler, ArtifactHandler, ArtifactoryHandler, PlanHandler


def get_artifact_handler(
    session: Annotated[Session, Depends(get_db)],
    artifactory_handler: Annotated[ArtifactoryHandler, Depends(get_artifactory_handler)],
    artifact_archive_handler: Annotated[ArtifactArchiveHandler, Depends(get_artifact_archive_handler)],
    plan_handler: Annotated[PlanHandler, Depends(get_plan_handler)],
) -> Generator[ArtifactHandler, None, None]:
    yield ArtifactHandler(
        session=session,
        artifactory_handler=artifactory_handler,
        plan_handler=plan_handler,
        artifact_archive_handler=artifact_archive_handler,
    )
