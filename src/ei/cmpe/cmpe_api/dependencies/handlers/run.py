"""
Module of dependencies for RunHandler(s)
"""

from collections.abc import Generator
from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from ei.cmpe.cmpe_api.dependencies.database import get_db
from ei.cmpe.cmpe_api.dependencies.handlers.artifact import get_artifact_handler
from ei.cmpe.cmpe_api.dependencies.handlers.artifact_archive import get_artifact_archive_handler
from ei.cmpe.cmpe_api.dependencies.handlers.terraform import get_terraform_handler
from ei.cmpe.cmpe_api.handlers import (
    ArtifactArchiveHandler,
    ArtifactHandler,
    BaseRunHandler,
    RunHandler,
    TerraformHandler,
)


def get_base_run_handler(
    session: Annotated[Session, Depends(get_db)],
    artifact_archive_handler: Annotated[ArtifactArchiveHandler, Depends(get_artifact_archive_handler)],
) -> Generator[BaseRunHandler, None, None]:
    """
    This dependency use the BaseRunHandler for when the usage of Artifactory
    and Terraform is not needed
    """
    yield BaseRunHandler(session=session, artifact_archive_handler=artifact_archive_handler)


def get_run_handler(
    session: Annotated[Session, Depends(get_db)],
    artifact_archive_handler: Annotated[ArtifactArchiveHandler, Depends(get_artifact_archive_handler)],
    artifact_handler: Annotated[ArtifactHandler, Depends(get_artifact_handler)],
    terraform_handler: Annotated[TerraformHandler, Depends(get_terraform_handler)],
):
    yield RunHandler(
        session=session,
        artifact_archive_handler=artifact_archive_handler,
        artifact_handler=artifact_handler,
        terraform_handler=terraform_handler,
    )
