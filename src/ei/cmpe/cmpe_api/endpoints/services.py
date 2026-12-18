from typing import Annotated

from fastapi import APIRouter, Depends, Query, Response

from ei.cmpe.cmpe_api.dependencies import get_service_handler, user_authorization
from ei.cmpe.cmpe_api.handlers.service import ServiceHandler
from ei.cmpe.cmpe_api.lib import CustomParams
from ei.cmpe.cmpe_api.orm.types import CategoryEnum, PlatformEnum, StageEnum, ToolEnum
from ei.cmpe.cmpe_api.schemas import ServiceVariable, User, UserServiceRead
from ei.cmpe.cmpe_api.utils import paginate_response

router = APIRouter(prefix="/services")


@router.get("/", response_model=list[UserServiceRead])
def fetch_services(
    response: Response,
    name: Annotated[str | None, Query(max_length=25)] = None,
    # owner_team_name: Annotated[Union[str, None], Query(max_length=4, min_length=4)] = None,
    platform: Annotated[PlatformEnum | None, None] = None,
    service_category: Annotated[CategoryEnum | None, Query(alias="category")] = None,
    pipeline: Annotated[str | None, Query(alias="pipeline")] = None,
    stage: Annotated[StageEnum | None, Query(alias="stage")] = None,
    tool: Annotated[ToolEnum | None, None] = None,
    user: User = Depends(user_authorization),
    params: CustomParams = Depends(),
    service_handler: ServiceHandler = Depends(get_service_handler),
):
    """
    Fetch all services
    to fetch only the services that the user (and its teams) has access to, call fetch_user_services instead
    """
    return paginate_response(
        response,
        service_handler.fetch_in_db(
            name=name,
            service_category=service_category,
            pipeline=pipeline,
            platform=platform,
            stage=stage,
            tool=tool,
            params=params,
        ),
    )


@router.get("/{service_id}", response_model=UserServiceRead)
def get_service(
    service_id: int,
    user: User = Depends(user_authorization),
    service_handler: ServiceHandler = Depends(get_service_handler),
):
    """
    Get a service
    """
    return service_handler.get_user_service(service_id=service_id, user=user)


@router.get("/{service_name}/versions", response_model=list[str])
def get_service_versions(
    service_name: str,
    user: User = Depends(user_authorization),
    service_handler: ServiceHandler = Depends(get_service_handler),
):
    """
    Get service versions based on its name.
    """
    _ = service_handler.get_user_service_from_name(service_name, user)
    return service_handler.get_service_versions(name=service_name)


@router.get("/{service_id}/form", response_model=list[ServiceVariable], response_model_exclude_unset=True)
def get_service_form(
    service_id: int,
    user: User = Depends(user_authorization),
    service_handler: ServiceHandler = Depends(get_service_handler),
):
    """
    Get the template of a service
    """
    return service_handler.get_form(user, service_id)
