"""
Module for /admin/terraform/workspaces/.../vars endpoints
"""

from fastapi import APIRouter, Depends, status

from ei.cmpe.cmpe_api.dependencies import get_terraform_handler
from ei.cmpe.cmpe_api.handlers import TerraformHandler
from ei.cmpe.cmpe_api.lib.terraform.schemas import WorkspaceVariable
from ei.cmpe.cmpe_api.orm.types import RegionStageEnum
from ei.cmpe.cmpe_api.schemas import WorkspaceVariableAttributesCreate, WorkspaceVariableAttributesUpdate

router = APIRouter(prefix="/{workspace_id}/vars")


@router.get("/", response_model=list[WorkspaceVariable])
def fetch_workspace_variables(
    stage: RegionStageEnum, workspace_id: str, tfe_handler: TerraformHandler = Depends(get_terraform_handler)
):
    """
    Fetch Terraform workspace variables

    [https://developer.hashicorp.com/terraform/enterprise/api-docs/workspace-variables#list-variables](https://developer.hashicorp.com/terraform/enterprise/api-docs/workspace-variables#list-variables)
    """
    return tfe_handler.list_workspace_variables(workspace_id)


@router.post("/", response_model=WorkspaceVariable)
def create_workspace_variable(
    stage: RegionStageEnum,
    workspace_id: str,
    workspace_variable: WorkspaceVariableAttributesCreate,
    tfe_handler: TerraformHandler = Depends(get_terraform_handler),
):
    """
    Create a Terraform workspace variable

    [https://developer.hashicorp.com/terraform/enterprise/api-docs/workspace-variables#create-a-variable](https://developer.hashicorp.com/terraform/enterprise/api-docs/workspace-variables#create-a-variable)
    """
    return tfe_handler.create_workspace_variable(workspace_id=workspace_id, workspace_variable=workspace_variable)


@router.delete("/{variable_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_workspace_variable(
    stage: RegionStageEnum,
    workspace_id: str,
    variable_id: str,
    tfe_handler: TerraformHandler = Depends(get_terraform_handler),
):
    """
    Delete a Terraform workspace variable

    [https://developer.hashicorp.com/terraform/enterprise/api-docs/workspace-variables#delete-variables](https://developer.hashicorp.com/terraform/enterprise/api-docs/workspace-variables#delete-variables)
    """
    tfe_handler.delete_workspace_variable(workspace_id=workspace_id, variable_id=variable_id)


@router.patch("/{variable_id}", response_model=WorkspaceVariable)
def update_workspace_variable(
    stage: RegionStageEnum,
    workspace_id: str,
    variable_id: str,
    workspace_variable: WorkspaceVariableAttributesUpdate,
    tfe_handler: TerraformHandler = Depends(get_terraform_handler),
):
    """
    Update a Terraform workspace variable

    [https://developer.hashicorp.com/terraform/enterprise/api-docs/workspace-variables#update-variables](https://developer.hashicorp.com/terraform/enterprise/api-docs/workspace-variables#update-variables)
    """
    return tfe_handler.update_workspace_variable(
        workspace_id=workspace_id, variable_id=variable_id, payload=workspace_variable
    )
