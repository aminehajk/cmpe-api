"""
Module for the definition of the router of the endpoints `/robins`
"""

from __future__ import annotations

from fastapi import APIRouter, Depends, Response

from ei.cmpe.cmpe_api.dependencies import get_robin_application_handler, user_authorization
from ei.cmpe.cmpe_api.handlers import RobinApplicationHandler
from ei.cmpe.cmpe_api.lib import CustomParams
from ei.cmpe.cmpe_api.schemas import RobinRead, User, UserContext
from ei.cmpe.cmpe_api.utils import paginate_response

router = APIRouter(prefix="/robins")

UserContext.model_rebuild()
RobinRead.model_rebuild()


@router.get("/", response_model=list[RobinRead])
def fetch_robin_applications(
    response: Response,
    user: User = Depends(user_authorization),
    params: CustomParams = Depends(),
    robin_application_handler: RobinApplicationHandler = Depends(get_robin_application_handler),
):
    """
    Fetch Robin applications for the current user (teams allowed on the platform).
    """
    return paginate_response(response, robin_application_handler.fetch_in_db_for_teams(user.effective_teams, params))


@router.get("/context", response_model=UserContext)
def get_user_project_context(
    user: User = Depends(user_authorization),
    robin_application_handler: RobinApplicationHandler = Depends(get_robin_application_handler),
):
    robins = robin_application_handler.fetch_in_db_for_teams(user.effective_teams)

    return UserContext(official_team=user.official_team, robins=[RobinRead.model_validate(r) for r in robins])
