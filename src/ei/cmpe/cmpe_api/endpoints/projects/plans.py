"""
Module for the definition of /projects/plan/{plan_id} endpoints
"""

from fastapi import APIRouter, Depends, Response, status

from ei.cmpe.cmpe_api.dependencies import get_artifact_handler, get_plan_handler, user_authorization
from ei.cmpe.cmpe_api.handlers import ArtifactHandler, PlanHandler
from ei.cmpe.cmpe_api.lib import CustomParams
from ei.cmpe.cmpe_api.schemas import ArtifactBaseRead, ArtifactRead, PlanRead, User
from ei.cmpe.cmpe_api.utils import paginate_response

router = APIRouter(prefix="/plan/{plan_id}")


@router.get("/", response_model=PlanRead)
def get_plan(
    plan_id: int, user: User = Depends(user_authorization), plan_handler: PlanHandler = Depends(get_plan_handler)
):
    """
    Get a plan
    """
    plan = plan_handler.get_by_user(plan_id=plan_id, user=user)
    return plan


@router.delete(
    "/",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_plan(
    plan_id: int, user: User = Depends(user_authorization), plan_handler: PlanHandler = Depends(get_plan_handler)
):
    """
    Delet a plan
    """
    plan_handler.delete_by_user(plan_id=plan_id, user=user)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post(
    "/build",
    response_model=ArtifactRead,
)
def build_artifact(
    plan_id: int,
    user: User = Depends(user_authorization),
    artifact_handler: ArtifactHandler = Depends(get_artifact_handler),
    plan_handler: PlanHandler = Depends(get_plan_handler),
):
    """
    Build an artifact of a plan
    """
    _ = plan_handler.get_by_user(plan_id=plan_id, user=user)
    return artifact_handler.create_hcl_files(plan_id=plan_id)


@router.get("/artifacts", response_model=list[ArtifactBaseRead])
def fetch_artifacts(
    plan_id: int,
    response: Response,
    params: CustomParams = Depends(),
    user: User = Depends(user_authorization),
    artifact_handler: ArtifactHandler = Depends(get_artifact_handler),
    plan_handler: PlanHandler = Depends(get_plan_handler),
):
    """
    Fetch all artifacts of a plan
    """
    _ = plan_handler.get_by_user(plan_id, user)
    return paginate_response(response, artifact_handler.fetch_in_db(plan_id, params))
