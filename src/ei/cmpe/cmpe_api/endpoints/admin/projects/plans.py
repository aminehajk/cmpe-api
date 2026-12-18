"""
Module for the definition of the endpoints /admin/projects/plan/{plan_id}
"""

from fastapi import APIRouter, Depends, Response, status

from ei.cmpe.cmpe_api.dependencies import get_artifact_handler, get_plan_handler
from ei.cmpe.cmpe_api.handlers import ArtifactHandler, PlanHandler
from ei.cmpe.cmpe_api.lib import CustomParams
from ei.cmpe.cmpe_api.schemas import ArtifactBaseRead, ArtifactRead, PlanRead
from ei.cmpe.cmpe_api.utils import paginate_response

router = APIRouter(prefix="/plan/{plan_id}")


@router.delete("/", status_code=status.HTTP_204_NO_CONTENT)
def delete_plan(plan_id: int, plan_handler: PlanHandler = Depends(get_plan_handler)):
    """
    Delete a plan
    """
    plan_handler.delete_in_db(plan_id=plan_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/", response_model=PlanRead)
def get_plan(plan_id: int, plan_handler: PlanHandler = Depends(get_plan_handler)):
    """
    Get a plan
    """
    plan = plan_handler.get_in_db(plan_id=plan_id)
    return plan


@router.post("/build", response_model=ArtifactRead)
def build_artifact(plan_id: int, artifact_handler: ArtifactHandler = Depends(get_artifact_handler)):
    """
    Build an artifact of a plan
    """
    return artifact_handler.create_hcl_files(plan_id=plan_id)


@router.get("/artifacts", response_model=list[ArtifactBaseRead])
def fetch_artifacts(
    plan_id: int,
    response: Response,
    params: CustomParams = Depends(),
    artifact_handler: ArtifactHandler = Depends(get_artifact_handler),
):
    """
    Fetch all artifacts of a plan
    """
    return paginate_response(response, artifact_handler.fetch_in_db(plan_id, params))
