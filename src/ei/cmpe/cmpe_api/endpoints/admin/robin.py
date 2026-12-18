"""
Module for the definition of the router of the endpoints `/admin/robins`
"""

from fastapi import APIRouter, Depends, Response, status

from ei.cmpe.cmpe_api.dependencies import get_robin_application_handler
from ei.cmpe.cmpe_api.handlers import RobinApplicationHandler
from ei.cmpe.cmpe_api.lib import CustomParams
from ei.cmpe.cmpe_api.schemas import RobinRead, RobinWrite
from ei.cmpe.cmpe_api.utils import paginate_response

router = APIRouter(prefix="/robins")


@router.post("/", response_model=RobinRead, status_code=status.HTTP_201_CREATED)
def create_robin_application(
    robin: RobinWrite, robin_application_handler: RobinApplicationHandler = Depends(get_robin_application_handler)
):
    """
    Create a new Robin application in the database.
    """
    return robin_application_handler.create_in_db(robin)


@router.get("/", response_model=list[RobinRead])
def fetch_robin_applications(
    response: Response,
    team: str | None = None,
    params: CustomParams = Depends(),
    robin_application_handler: RobinApplicationHandler = Depends(get_robin_application_handler),
):
    """
    Fetch Robins applications from the database.
    """
    return paginate_response(response, robin_application_handler.fetch_in_db(team, params))


@router.delete("/{robin_name}", status_code=status.HTTP_204_NO_CONTENT)
def delete_robin_application(
    robin_name: str, robin_application_handler: RobinApplicationHandler = Depends(get_robin_application_handler)
):
    """
    Delete an existing Robin application from the database.
    """
    robin_application_handler.delete_in_db(robin_name)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/{robin_name}")
def get_robin_application(
    robin_name: str, robin_application_handler: RobinApplicationHandler = Depends(get_robin_application_handler)
):
    """
    Get an existing robin application
    """
    return robin_application_handler.get_in_db(robin_name)


@router.put("/{robin_name}", response_model=RobinRead)
def update_robin(
    robin_name: str,
    robin: RobinWrite,
    robin_application_handler: RobinApplicationHandler = Depends(get_robin_application_handler),
):
    """
    Update an existing Robin application
    """
    return robin_application_handler.update_in_db(robin_name, robin)
