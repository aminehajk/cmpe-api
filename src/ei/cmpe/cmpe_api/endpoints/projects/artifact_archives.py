"""
Module for the definition of /projects/plan/artifact/archive/{artifact_archive_id} endpoints
"""

from fastapi import APIRouter, Depends, Response, status
from fastapi.responses import FileResponse

from ei.cmpe.cmpe_api.dependencies import get_artifact_archive_handler, user_authorization
from ei.cmpe.cmpe_api.handlers import ArtifactArchiveHandler
from ei.cmpe.cmpe_api.schemas import ArtifactArchiveRead, User

router = APIRouter(prefix="/plan/artifact/archive/{artifact_archive_id}")


@router.delete("/", status_code=status.HTTP_204_NO_CONTENT)
def delete_artifact_archive(
    artifact_archive_id: int,
    user: User = Depends(user_authorization),
    artifact_archive_handler: ArtifactArchiveHandler = Depends(get_artifact_archive_handler),
):
    """
    Delete an artifact
    """
    artifact_archive_handler.delete_by_user(artifact_archive_id=artifact_archive_id, user=user)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/", response_model=ArtifactArchiveRead)
def get_artifact_archive(
    artifact_archive_id: int,
    user: User = Depends(user_authorization),
    artifact_archive_handler: ArtifactArchiveHandler = Depends(get_artifact_archive_handler),
):
    """
    Get an artifact
    """
    return artifact_archive_handler.get_by_user(artifact_archive_id=artifact_archive_id, user=user)


@router.get("/download", response_class=FileResponse)
def download_artifact(
    artifact_archive_id: int,
    user: User = Depends(user_authorization),
    artifact_archive_handler: ArtifactArchiveHandler = Depends(get_artifact_archive_handler),
):
    """
    Download the archive of an artifact
    """
    artifact_archive = artifact_archive_handler.get_by_user(artifact_archive_id=artifact_archive_id, user=user)
    return artifact_archive_handler.download(artifact_archive)
