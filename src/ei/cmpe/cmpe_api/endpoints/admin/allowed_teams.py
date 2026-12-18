"""
Module for the definition of the endpoints /admin/allowed_teams
"""

from fastapi import APIRouter, Depends, Response, status

from ei.cmpe.cmpe_api.dependencies import get_allowed_team_handler
from ei.cmpe.cmpe_api.handlers import AllowedTeamHandler
from ei.cmpe.cmpe_api.lib import CustomParams
from ei.cmpe.cmpe_api.schemas import AllowedTeamRead, AllowedTeamWrite
from ei.cmpe.cmpe_api.utils import paginate_response

router = APIRouter(prefix="/allowed_teams")


@router.post("/", response_model=AllowedTeamRead, status_code=status.HTTP_201_CREATED)
def create_allowed_team(
    allowed_team: AllowedTeamWrite, allowed_team_handler: AllowedTeamHandler = Depends(get_allowed_team_handler)
):
    """
    Create a new allowed team in the database.
    """
    return allowed_team_handler.create_in_db(allowed_team)


@router.get("/", response_model=list[AllowedTeamRead])
def fetch_allowed_teams(
    response: Response,
    params: CustomParams = Depends(),
    allowed_team_handler: AllowedTeamHandler = Depends(get_allowed_team_handler),
):
    """
    Fetch allowed teams from the database.
    """
    return paginate_response(response, allowed_team_handler.fetch_in_db(params))


@router.delete("/{code}", status_code=status.HTTP_204_NO_CONTENT)
def delete_allowed_team(code: str, allowed_team_handler: AllowedTeamHandler = Depends(get_allowed_team_handler)):
    """
    Delete an allowed_team from the database.

    - **code** : code of the allowed team to delete
    """
    allowed_team_handler.delete_in_db(code)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/{code}", response_model=AllowedTeamRead)
def get_allowed_team(code: str, allowed_team_handler: AllowedTeamHandler = Depends(get_allowed_team_handler)):
    """
    Get an allowed team from the database.

    - **code** : code of the allowed team to get
    """
    return allowed_team_handler.get_in_db(code)
