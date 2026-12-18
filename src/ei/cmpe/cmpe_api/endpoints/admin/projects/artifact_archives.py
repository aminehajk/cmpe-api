"""
Module for the definition of /projects/plan/artifact/archive/{artifact_archive_id} endpoints
"""

from fastapi import APIRouter, Depends, Response, status
from fastapi.responses import FileResponse

from ei.cmpe.cmpe_api.dependencies import get_artifact_archive_handler
from ei.cmpe.cmpe_api.handlers import ArtifactArchiveHandler
from ei.cmpe.cmpe_api.schemas import ArtifactArchiveRead

router = APIRouter(prefix="/plan/artifact/archive/{artifact_archive_id}")


@router.delete("/", status_code=status.HTTP_204_NO_CONTENT)
def delete_artifact_archive(
    artifact_archive_id: int, artifact_archive_handler: ArtifactArchiveHandler = Depends(get_artifact_archive_handler)
):
    """
    Delete an artifact
    """
    artifact_archive_handler.delete_in_db(artifact_archive_id=artifact_archive_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/", response_model=ArtifactArchiveRead)
def get_artifact_archive(
    artifact_archive_id: int, artifact_archive_handler: ArtifactArchiveHandler = Depends(get_artifact_archive_handler)
):
    """
    Get an archive of an artifact
    """
    return artifact_archive_handler.get_in_db(artifact_archive_id=artifact_archive_id)


@router.get("/download", response_class=FileResponse)
def download_artifact(
    artifact_archive_id: int, artifact_archive_handler: ArtifactArchiveHandler = Depends(get_artifact_archive_handler)
):
    """
    Download an archive of an artifact
    """
    artifact_archive = artifact_archive_handler.get_in_db(artifact_archive_id=artifact_archive_id)
    return artifact_archive_handler.download(artifact_archive)
