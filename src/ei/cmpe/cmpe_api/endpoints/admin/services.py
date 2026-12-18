"""
Module definition of the endpoints for /admin/services
"""

from typing import Any

from fastapi import APIRouter, Depends, Response, status

from ei.cmpe.cmpe_api.dependencies import get_service_handler
from ei.cmpe.cmpe_api.handlers import ServiceHandler
from ei.cmpe.cmpe_api.lib import CustomParams
from ei.cmpe.cmpe_api.schemas import ServiceRead, ServiceWrite, TeamToServiceTeamOnlyRead
from ei.cmpe.cmpe_api.utils import paginate_response

router = APIRouter(prefix="/services")


@router.post("/", response_model=ServiceRead, status_code=status.HTTP_201_CREATED)
def create_service(service: ServiceWrite, service_handler: ServiceHandler = Depends(get_service_handler)):
    """
    Create a new service in the database.
    """
    _ = service_handler.check_repository_allowed(service.stage)
    return service_handler.create(service)


@router.get("/", response_model=list[ServiceRead])
def fetch_services(
    response: Response, params: CustomParams = Depends(), service_handler: ServiceHandler = Depends(get_service_handler)
):
    """
    Fetch services from the database.
    """
    return paginate_response(response, service_handler.fetch_in_db(params=params))


@router.delete("/{service_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_service(service_id: int, service_handler: ServiceHandler = Depends(get_service_handler)):
    """
    Delete a service from the database.
    """
    service_handler.delete_in_db(service_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/{service_id}", response_model=ServiceRead)
def get_service(service_id: int, service_handler: ServiceHandler = Depends(get_service_handler)):
    """
    Get a service from the database.
    """
    return service_handler.get_in_db(service_id)


@router.get("/{service_name}/versions", response_model=list[str])
def get_service_versions(service_name: str, service_handler: ServiceHandler = Depends(get_service_handler)):
    """
    Get service versions based on its name.
    """
    return service_handler.get_service_versions(name=service_name)


@router.get("/{service_id}/variables", response_model=list[dict[str, Any]])
def get_service_input_form(service_id: int, service_handler: ServiceHandler = Depends(get_service_handler)):
    """
    Get a service input form (its variables) from the database.
    """
    service = service_handler.get_in_db(service_id)
    return service.input_form


@router.get("/{service_id}/teams", response_model=list[TeamToServiceTeamOnlyRead])
def get_service_teams(service_id: int, service_handler: ServiceHandler = Depends(get_service_handler)):
    """
    List the teams of a service
    """
    return service_handler.get_teams_in_db(service_id)


@router.put("/{service_id}", response_model=ServiceRead)
def update_service(
    service_id: int, service: ServiceWrite, service_handler: ServiceHandler = Depends(get_service_handler)
):
    """
    Update a service from the database.
    """
    return service_handler.update_in_db(service_id, service)
