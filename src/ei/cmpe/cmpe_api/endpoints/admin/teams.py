"""
Module for the definition of the router of the endpoints `/admin/teams`
"""

from typing import Any

from fastapi import APIRouter, Depends, Response, status

from ei.cmpe.cmpe_api.dependencies import get_astro_team_handler
from ei.cmpe.cmpe_api.handlers import AstroTeamHandler
from ei.cmpe.cmpe_api.lib import CustomParams
from ei.cmpe.cmpe_api.schemas import AstroTeamRead, AstroTeamWrite
from ei.cmpe.cmpe_api.utils import paginate_response

router = APIRouter(prefix="/teams")


@router.post("/", response_model=AstroTeamRead, status_code=status.HTTP_201_CREATED)
def create_team(team: AstroTeamWrite, astro_team_handler: AstroTeamHandler = Depends(get_astro_team_handler)):
    """
    Create a new Astro team in the database.
    """
    return astro_team_handler.create_in_db(team)


@router.get("/", response_model=list[AstroTeamRead])
def fetch_teams(
    response: Response,
    params: CustomParams = Depends(),
    astro_team_handler: AstroTeamHandler = Depends(get_astro_team_handler),
):
    """
    Fetch Astro teams from the database.
    """
    return paginate_response(response, astro_team_handler.fetch_in_db(params))


@router.delete("/{astro_team_name}", status_code=status.HTTP_204_NO_CONTENT)
def delete_team(astro_team_name: str, astro_team_handler: AstroTeamHandler = Depends(get_astro_team_handler)):
    """
    Delete an Astro team from the database.
    """
    astro_team_handler.delete_in_db(astro_team_name)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/{astro_team_name}")
def get_team(astro_team_name: str, astro_team_handler: AstroTeamHandler = Depends(get_astro_team_handler)):
    """
    Get a team from the database.
    """
    return astro_team_handler.get_in_db(astro_team_name)


@router.put("/{astro_team_name}", response_model=AstroTeamRead)
def update_team(
    astro_team_name: str,
    astro_team: AstroTeamWrite,
    astro_team_handler: AstroTeamHandler = Depends(get_astro_team_handler),
):
    """
    Update a project from the database.
    """
    return astro_team_handler.update_in_db(astro_team_name, astro_team)


@router.put("/{astro_team_name}/services", response_model=AstroTeamRead)
def update_team_services(
    astro_team_name: str,
    services: Any,  # TODO NOT ANY
    astro_team_handler: AstroTeamHandler = Depends(get_astro_team_handler),
):
    raise NotImplementedError()
