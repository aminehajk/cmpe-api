"""
Module for the definition of /projects endpoints
"""

from typing import Annotated

from fastapi import APIRouter, Depends, Query, Response, status

from ei.cmpe.cmpe_api.dependencies import get_plan_handler, get_project_handler, user_authorization
from ei.cmpe.cmpe_api.handlers import PlanHandler, ProjectHandler
from ei.cmpe.cmpe_api.lib import CustomParams
from ei.cmpe.cmpe_api.orm.types import ProjectTypeEnum
from ei.cmpe.cmpe_api.schemas import (
    PlanRead,
    PlanReadBase,
    PlanServiceWrite,
    ProjectRead,
    ProjectWrite,
    User,
    UserProjectRead,
)
from ei.cmpe.cmpe_api.utils import paginate_response

router = APIRouter()


@router.post("/", response_model=ProjectRead, status_code=status.HTTP_201_CREATED)
def create_project(
    project: ProjectWrite,
    user: User = Depends(user_authorization),
    project_handler: ProjectHandler = Depends(get_project_handler),
):
    """
    Create a user project
    """
    return project_handler.create_project(project, user)


@router.get("/", response_model=list[UserProjectRead])
def fetch_projects(
    response: Response,
    name: Annotated[str | None, Query(max_length=50)] = None,
    responsible_robin_name: Annotated[str | None, Query(max_length=4, min_length=4)] = None,
    suffix: Annotated[str | None, Query(max_length=50)] = None,
    administration_group: Annotated[str | None, Query(max_length=50)] = None,
    distribution_list: Annotated[str | None, Query(max_length=100)] = None,
    ad_organizational_unit: Annotated[str | None, Query(max_length=100)] = None,
    ci_service_account: Annotated[str | None, Query(max_length=25)] = None,
    project_type: Annotated[ProjectTypeEnum, None] = None,  # type: ignore[assignment]
    deleted: Annotated[bool, None] = False,
    user: User = Depends(user_authorization),
    params: CustomParams = Depends(),
    project_handler: ProjectHandler = Depends(get_project_handler),
    sort_by: Annotated[str, Query()] = "id",
):
    """
    Fetch all the projects belonging to the user team(s)
    """
    return paginate_response(
        response,
        project_handler.fetch(
            params,
            user,
            name=name,
            project_type=project_type,
            responsible_robin_name=responsible_robin_name,
            suffix=suffix,
            administration_group=administration_group,
            distribution_list=distribution_list,
            ad_organizational_unit=ad_organizational_unit,
            ci_service_account=ci_service_account,
            deleted=deleted,
            sort_by=sort_by,
        ),
    )


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_project(
    project_id: int,
    user: User = Depends(user_authorization),
    project_handler: ProjectHandler = Depends(get_project_handler),
):
    """
    Delete a user project from the database
    Actually just update the deletion status of the project
    """
    project_handler.delete_project(project_id, user)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/{project_id}", response_model=UserProjectRead)
def get_project(
    project_id: int,
    user: User = Depends(user_authorization),
    project_handler: ProjectHandler = Depends(get_project_handler),
):
    """
    Fetch a specific project belonging to the user team(s)
    """
    return project_handler.get_project(user, project_id)


@router.put("/{project_id}", response_model=ProjectRead)
def update_project(
    project_id: int,
    project: ProjectWrite,
    user: User = Depends(user_authorization),
    project_handler: ProjectHandler = Depends(get_project_handler),
):
    """
    Update a user project from the database
    """
    return project_handler.update_project(project_id, project, user)


@router.post("/{project_id}/plan", response_model=PlanRead, status_code=status.HTTP_201_CREATED)
def create_plan(
    project_id: int,
    payload: list[PlanServiceWrite],
    user: User = Depends(user_authorization),
    plan_handler: PlanHandler = Depends(get_plan_handler),
):
    """
    Create the plan of a project
    """
    plan = plan_handler.create_by_user(project_id=project_id, payload=payload, user=user)
    return plan


@router.get("/{project_id}/plans", response_model=list[PlanReadBase])
def fetch_plans(
    project_id: int,
    response: Response,
    params: CustomParams = Depends(),
    user: User = Depends(user_authorization),
    plan_handler: PlanHandler = Depends(get_plan_handler),
    project_handler: ProjectHandler = Depends(get_project_handler),
):
    """
    Fetch all plans of a project
    """
    _ = project_handler.get_project(user, project_id)
    return paginate_response(response, plan_handler.fetch_in_db(project_id, params))
