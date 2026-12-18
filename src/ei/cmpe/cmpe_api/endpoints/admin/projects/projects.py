"""
Module for the definition of the endpoints /admin/projects
"""

from fastapi import APIRouter, Depends, Response, status

from ei.cmpe.cmpe_api.dependencies import admin_authorization, get_plan_handler, get_project_handler
from ei.cmpe.cmpe_api.handlers import PlanHandler, ProjectHandler
from ei.cmpe.cmpe_api.lib import CustomParams
from ei.cmpe.cmpe_api.schemas import PlanRead, PlanReadBase, PlanServiceWrite, ProjectRead, ProjectWrite, User
from ei.cmpe.cmpe_api.utils import paginate_response

router = APIRouter()


@router.post("/", response_model=ProjectRead, status_code=status.HTTP_201_CREATED)
def create_project(
    project: ProjectWrite,
    user: User = Depends(admin_authorization),
    project_handler: ProjectHandler = Depends(get_project_handler),
):
    """
    Create a new project in the database.
    """
    return project_handler.create_in_db(project, user)


@router.get("/", response_model=list[ProjectRead])
def fetch_projects(
    response: Response, params: CustomParams = Depends(), project_handler: ProjectHandler = Depends(get_project_handler)
):
    """
    Fetch projects from the database.
    """
    return paginate_response(response, project_handler.fetch_in_db(params))


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_project(project_id: int, project_handler: ProjectHandler = Depends(get_project_handler)):
    """
    Delete an existing project from the database.
    """
    project_handler.delete_in_db(project_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/{project_id}", response_model=ProjectRead)
def get_project(project_id: int, project_handler: ProjectHandler = Depends(get_project_handler)):
    """
    Get an existing project.
    """
    return project_handler.get_in_db(project_id)


@router.put("/{project_id}", response_model=ProjectRead)
def update_project(
    project_id: int,
    project: ProjectWrite,
    user: User = Depends(admin_authorization),
    project_handler: ProjectHandler = Depends(get_project_handler),
):
    """
    Update an existing project.
    """
    return project_handler.update_in_db(project_id, project, user)


@router.post("/{project_id}/plan", response_model=PlanRead, status_code=status.HTTP_201_CREATED)
def create_plan(
    project_id: int, payload: list[PlanServiceWrite], plan_handler: PlanHandler = Depends(get_plan_handler)
):
    """
    Create a new plan
    """
    plan = plan_handler.create_from_project(project_id=project_id, payload=payload)
    return plan


@router.get("/{project_id}/plans", response_model=list[PlanReadBase])
def fetch_plans(
    project_id: int,
    response: Response,
    params: CustomParams = Depends(),
    plan_handler: PlanHandler = Depends(get_plan_handler),
):
    """
    Fetch all plans of a project
    """
    return paginate_response(response, plan_handler.fetch_in_db(project_id, params))
