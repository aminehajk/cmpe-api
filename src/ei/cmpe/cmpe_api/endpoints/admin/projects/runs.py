"""
Module for the definition of the endpoints /admin/projects/{project_id}/plan/artifact/runs
"""

from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, Query, Response, status

from ei.cmpe.cmpe_api.dependencies import admin_authorization, get_base_run_handler, get_run_handler
from ei.cmpe.cmpe_api.handlers import RunHandler
from ei.cmpe.cmpe_api.lib import CustomParams
from ei.cmpe.cmpe_api.orm.types import RegionStageEnum
from ei.cmpe.cmpe_api.schemas import RunRead, User
from ei.cmpe.cmpe_api.utils import paginate_response

router = APIRouter(prefix="/plan/artifact/{artifact_id}/runs")


@router.post("/{stage}", response_model=RunRead, status_code=status.HTTP_201_CREATED)
def deploy(
    artifact_id: int,
    stage: RegionStageEnum,
    background_tasks: BackgroundTasks,
    user: User = Depends(admin_authorization),
    run_handler: RunHandler = Depends(get_run_handler),
):
    """
    Deploy a artifact to a specific stage
    """
    return run_handler.deploy(artifact_id=artifact_id, stage=stage, user=user, background_tasks=background_tasks)


@router.get("/", response_model=list[RunRead])
def fetch_runs(
    response: Response,
    artifact_id: int,
    params: CustomParams = Depends(),
    status_str: Annotated[str | None, Query(alias="status")] = None,
    applicant: Annotated[str | None, Query()] = None,
    run_handler: RunHandler = Depends(get_base_run_handler),
):
    """
    Fetch runs from the database.
    """
    return paginate_response(
        response,
        run_handler.fetch_in_db(artifact_id=artifact_id, status_str=status_str, applicant=applicant, params=params),
    )


@router.get("/{run_id}", response_model=RunRead)
def get_run(artifact_id: int, run_id: int, run_handler: RunHandler = Depends(get_base_run_handler)):
    """
    Get a run from the database.
    """
    # TODO Assert that run belongs to that project
    return run_handler.get_in_db(run_id)
