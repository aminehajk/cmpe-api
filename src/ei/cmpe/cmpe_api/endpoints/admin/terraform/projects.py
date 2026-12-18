"""
Module for /admin/terraform/projects endpoints
"""

from fastapi import APIRouter, Depends, status

from ei.cmpe.cmpe_api.dependencies import get_terraform_handler
from ei.cmpe.cmpe_api.handlers import TerraformHandler
from ei.cmpe.cmpe_api.lib.terraform.schemas import Project, ProjectAttributesInput
from ei.cmpe.cmpe_api.orm.types import RegionStageEnum

router = APIRouter(prefix="/projects")


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_project(
    stage: RegionStageEnum, project_id: str, tfe_handler: TerraformHandler = Depends(get_terraform_handler)
):
    """
    Delete a Terraform project

    [https://developer.hashicorp.com/terraform/enterprise/api-docs/projects#delete-a-project](https://developer.hashicorp.com/terraform/enterprise/api-docs/projects#delete-a-project)
    """
    tfe_handler.delete_project(project_id=project_id)


@router.get("/{project_id}", response_model=Project)
def get_project(
    stage: RegionStageEnum, project_id: str, tfe_handler: TerraformHandler = Depends(get_terraform_handler)
):
    """
    Get a Terraform project.
    """
    return tfe_handler.get_project(project_id)


@router.patch("/{project_id}", response_model=Project)
def update_project(
    stage: RegionStageEnum,
    project_id: str,
    project: ProjectAttributesInput,
    tfe_handler: TerraformHandler = Depends(get_terraform_handler),
):
    """
    Update a Terraform project.

    [https://developer.hashicorp.com/terraform/enterprise/api-docs/projects#update-a-project](https://developer.hashicorp.com/terraform/enterprise/api-docs/projects#update-a-project)
    """
    return tfe_handler.update_project(project_id, payload=project)
