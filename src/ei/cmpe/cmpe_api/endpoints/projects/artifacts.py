"""
Module for the definition of /projects/plan/artifact/{artifact_id} endpoints
"""

from typing import Any

from fastapi import APIRouter, Depends, Response, status

from ei.cmpe.cmpe_api.dependencies import get_artifact_archive_handler, get_artifact_handler, user_authorization
from ei.cmpe.cmpe_api.handlers import ArtifactArchiveHandler, ArtifactHandler
from ei.cmpe.cmpe_api.lib import CustomParams
from ei.cmpe.cmpe_api.orm.types import RegionStageEnum
from ei.cmpe.cmpe_api.schemas import ArtifactArchiveRead, ArtifactForm, ArtifactRead, User
from ei.cmpe.cmpe_api.utils import paginate_response

router = APIRouter(prefix="/plan/artifact/{artifact_id}")


@router.delete("/", status_code=status.HTTP_204_NO_CONTENT)
def delete_artifact(
    artifact_id: int,
    user: User = Depends(user_authorization),
    artifact_handler: ArtifactHandler = Depends(get_artifact_handler),
):
    """
    Delete an artifact
    """
    artifact_handler.delete_by_user(artifact_id=artifact_id, user=user)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/", response_model=ArtifactRead)
def get_artifact(
    artifact_id: int,
    user: User = Depends(user_authorization),
    artifact_handler: ArtifactHandler = Depends(get_artifact_handler),
):
    """
    Get an artifact
    """
    return artifact_handler.get_by_user(artifact_id=artifact_id, user=user)


@router.get("/stages", response_model=list[RegionStageEnum])
def get_artifact_stages(
    artifact_id: int,
    user: User = Depends(user_authorization),
    artifact_handler: ArtifactHandler = Depends(get_artifact_handler),
):
    """
    Get an artifact stages list
    """
    _ = artifact_handler.get_by_user(artifact_id=artifact_id, user=user)
    return artifact_handler.get_stages(artifact_id=artifact_id)


@router.get("/form", response_model=list[ArtifactForm])
def get_artifact_form(
    artifact_id: int,
    user: User = Depends(user_authorization),
    artifact_handler: ArtifactHandler = Depends(get_artifact_handler),
):
    """
    Get artifact form
    """
    artifact = artifact_handler.get_by_user(artifact_id=artifact_id, user=user)
    return artifact_handler.get_form(artifact)


@router.post(
    "/create/{stage}",
    response_model=ArtifactArchiveRead,
)
def create_artifact_archive(
    artifact_id: int,
    stage: RegionStageEnum,
    payload: dict[str, Any],
    user: User = Depends(user_authorization),
    artifact_handler: ArtifactHandler = Depends(get_artifact_handler),
    artifact_archive_handler: ArtifactArchiveHandler = Depends(get_artifact_archive_handler),
):
    """
    Build an artifact of a plan
    """
    artifact = artifact_handler.get_by_user(artifact_id=artifact_id, user=user)
    return artifact_archive_handler.create_artifact_archive_object(artifact=artifact, stage=stage, payload=payload)


@router.post("/validate", response_model=ArtifactRead)
def validate_artifact(
    artifact_id: int,
    user: User = Depends(user_authorization),
    artifact_handler: ArtifactHandler = Depends(get_artifact_handler),
):
    """
    Publish the archives of an artifact to different artifactory instances based on its stages
    """
    artifact = artifact_handler.get_by_user(artifact_id=artifact_id, user=user)
    return artifact_handler.validate_artifact(artifact)


@router.get("/archives", response_model=list[ArtifactArchiveRead])
def fetch_archives(
    artifact_id: int,
    response: Response,
    params: CustomParams = Depends(),
    user: User = Depends(user_authorization),
    artifact_handler: ArtifactHandler = Depends(get_artifact_handler),
    artifact_archive_handler: ArtifactArchiveHandler = Depends(get_artifact_archive_handler),
):
    """
    Fetch all archives of an artifact
    """
    _ = artifact_handler.get_by_user(artifact_id, user)
    return paginate_response(response, artifact_archive_handler.fetch_in_db(artifact_id, params))
