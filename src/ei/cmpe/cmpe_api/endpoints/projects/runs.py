"""
Module for the definition of the endpoints /admin/projects/{project_id}/plan/artifact/runs
"""

from fastapi import APIRouter, BackgroundTasks, Depends, status
from loguru import logger

from ei.cmpe.cmpe_api.dependencies import get_artifact_handler, get_run_handler, user_authorization
from ei.cmpe.cmpe_api.handlers import ArtifactHandler, RunHandler
from ei.cmpe.cmpe_api.orm.types import RegionStageEnum
from ei.cmpe.cmpe_api.schemas import RunRead, User

router = APIRouter(prefix="/plan/artifact/{artifact_id}/runs/{stage}")


@router.post("/", response_model=RunRead, status_code=status.HTTP_201_CREATED)
def deploy(
    artifact_id: int,
    stage: RegionStageEnum,
    background_tasks: BackgroundTasks,
    user: User = Depends(user_authorization),
    artifact_handler: ArtifactHandler = Depends(get_artifact_handler),
    run_handler: RunHandler = Depends(get_run_handler),
):
    """
    Deploy a artifact to a specific stage
    """
    logger.trace(f"artifact_id:' {artifact_id} ' stage:'{stage}'")
    _ = artifact_handler.get_by_user(artifact_id=artifact_id, user=user)
    return run_handler.deploy(artifact_id=artifact_id, stage=stage, user=user, background_tasks=background_tasks)
