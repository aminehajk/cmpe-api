"""
Module for the definition of the router of the endpoints `/teams`
"""

from fastapi import APIRouter, Depends, Response

from ei.cmpe.cmpe_api.dependencies import get_astro_team_handler, user_authorization
from ei.cmpe.cmpe_api.handlers import AstroTeamHandler
from ei.cmpe.cmpe_api.lib import CustomParams
from ei.cmpe.cmpe_api.schemas import AstroTeamRead, User
from ei.cmpe.cmpe_api.utils import paginate_response

router = APIRouter(prefix="/teams")


@router.get("/", response_model=list[AstroTeamRead])
def fetch_teams(
    response: Response,
    user: User = Depends(user_authorization),
    params: CustomParams = Depends(),
    astro_team_handler: AstroTeamHandler = Depends(get_astro_team_handler),
):
    """
    Fetch Astro teams for the current user (intersection of user teams and allowed teams).
    """
    return paginate_response(response, astro_team_handler.fetch_for_teams(user.effective_teams, params))
