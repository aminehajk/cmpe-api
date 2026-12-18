"""
Module for the definition of the endpoints /admin/projects/plan/artifact/{artifact_id}
"""

from typing import Annotated, Any

from fastapi import APIRouter, Depends, Response, status
from fastapi import Path as FastAPIPath
from fastapi.responses import FileResponse

from ei.cmpe.cmpe_api.dependencies import get_artifact_archive_handler, get_artifact_handler
from ei.cmpe.cmpe_api.handlers import ArtifactArchiveHandler, ArtifactHandler
from ei.cmpe.cmpe_api.lib import CustomParams
from ei.cmpe.cmpe_api.orm.types import RegionStageEnum
from ei.cmpe.cmpe_api.schemas import ArtifactArchiveRead, ArtifactFileEnum, ArtifactForm, ArtifactRead
from ei.cmpe.cmpe_api.utils import paginate_response

router = APIRouter(prefix="/plan/artifact/{artifact_id}")


@router.delete("/", status_code=status.HTTP_204_NO_CONTENT)
def delete_artifact(artifact_id: int, artifact_handler: ArtifactHandler = Depends(get_artifact_handler)):
    """
    Delete an artifact
    """
    artifact_handler.delete_in_db(artifact_id=artifact_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/", response_model=ArtifactRead)
def get_artifact(artifact_id: int, artifact_handler: ArtifactHandler = Depends(get_artifact_handler)):
    """
    Get an artifact
    """
    return artifact_handler.get_in_db(artifact_id=artifact_id)


@router.get("/file/{file}", response_class=FileResponse)
def get_artifact_file(
    artifact_id: int,
    file: Annotated[ArtifactFileEnum, FastAPIPath(title="File to get")],
    artifact_handler: ArtifactHandler = Depends(get_artifact_handler),
):
    """
    Get a file of an artifact
    """
    artifact = artifact_handler.get_in_db(artifact_id=artifact_id)
    return artifact_handler.get_file(artifact=artifact, file_name=file.value)


@router.get("/stages", response_model=list[RegionStageEnum])
def get_artifact_stages(artifact_id: int, artifact_handler: ArtifactHandler = Depends(get_artifact_handler)):
    """
    Get an artifact stages list
    """
    return artifact_handler.get_stages(artifact_id=artifact_id)


@router.get("/form", response_model=list[ArtifactForm])
def get_artifact_user_form(artifact_id: int, artifact_handler: ArtifactHandler = Depends(get_artifact_handler)):
    """
    Get artifact form
    """
    artifact = artifact_handler.get_in_db(artifact_id=artifact_id)
    return artifact_handler.get_form(artifact)


@router.post(
    "/create/{stage}",
    response_model=ArtifactArchiveRead,
)
def create_artifact_archive(
    artifact_id: int,
    stage: RegionStageEnum,
    payload: dict[str, Any],
    artifact_handler: ArtifactHandler = Depends(get_artifact_handler),
    artifact_archive_handler: ArtifactArchiveHandler = Depends(get_artifact_archive_handler),
):
    """
    Build an artifact of a plan
    """
    artifact = artifact_handler.get_in_db(artifact_id=artifact_id)
    return artifact_archive_handler.create_artifact_archive_object(artifact=artifact, stage=stage, payload=payload)


@router.post("/validate", response_model=ArtifactRead)
def validate_artifact(artifact_id: int, artifact_handler: ArtifactHandler = Depends(get_artifact_handler)):
    """
    Publish the archives of an artifact to different artifactory instances based on its stages
    """
    artifact = artifact_handler.get_in_db(artifact_id=artifact_id)
    return artifact_handler.validate_artifact(artifact)


@router.get("/archives", response_model=list[ArtifactArchiveRead])
def fetch_archives(
    artifact_id: int,
    response: Response,
    params: CustomParams = Depends(),
    artifact_archive_handler: ArtifactArchiveHandler = Depends(get_artifact_archive_handler),
):
    """
    Fetch all archives of an artifact
    """
    return paginate_response(response, artifact_archive_handler.fetch_in_db(artifact_id, params))
