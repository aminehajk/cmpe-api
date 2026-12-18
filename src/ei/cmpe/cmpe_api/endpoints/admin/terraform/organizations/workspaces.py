"""
Module for /admin/terraform/organizations workspaces related endpoints
"""

from fastapi import APIRouter, Depends

from ei.cmpe.cmpe_api.dependencies import PaginationParameters, get_terraform_handler
from ei.cmpe.cmpe_api.handlers import TerraformHandler
from ei.cmpe.cmpe_api.lib.terraform.schemas import WorkspaceAttributesInput, WorkspaceOutput
from ei.cmpe.cmpe_api.orm.types import RegionStageEnum

router = APIRouter(prefix="/{organization_name}/workspaces")


@router.get("/", response_model=list[WorkspaceOutput])
def fetch_workspaces(
    stage: RegionStageEnum,
    organization_name: str,
    pagination_parameters: PaginationParameters,
    tfe_handler: TerraformHandler = Depends(get_terraform_handler),
):
    """
    Fetch Terraform workspaces.

    [https://developer.hashicorp.com/terraform/enterprise/api-docs/workspaces#list-workspaces](https://developer.hashicorp.com/terraform/enterprise/api-docs/workspaces#list-workspaces)
    """
    terraform_response = tfe_handler.list_workspaces(organization_name, pagination_parameters)

    return terraform_response.data


@router.post("/", response_model=WorkspaceOutput)
def create_workspace(
    stage: RegionStageEnum,
    organization_name: str,
    workspace: WorkspaceAttributesInput,
    tfe_project_id: str,
    tfe_handler: TerraformHandler = Depends(get_terraform_handler),
):
    """
    Create a Terraform workspace.

    [https://developer.hashicorp.com/terraform/enterprise/api-docs/workspaces#create-a-workspace](https://developer.hashicorp.com/terraform/enterprise/api-docs/workspaces#create-a-workspace)
    """
    return tfe_handler.create_workspace(organization_name, tfe_project_id, workspace)


@router.get("/{workspace_name}", response_model=WorkspaceOutput)
def get_workspace(
    stage: RegionStageEnum,
    organization_name: str,
    workspace_name: str,
    tfe_handler: TerraformHandler = Depends(get_terraform_handler),
):
    """
    Get a Terraform workspace.

    [https://developer.hashicorp.com/terraform/enterprise/api-docs/workspaces#show-workspace](https://developer.hashicorp.com/terraform/enterprise/api-docs/workspaces#show-workspace)
    """
    return tfe_handler.get_workspace(organization_name, workspace_name)


@router.put("/{workspace_name}", response_model=WorkspaceOutput)
def update_workspace(
    stage: RegionStageEnum,
    organization_name: str,
    workspace_name: str,
    workspace: WorkspaceAttributesInput,
    tfe_handler: TerraformHandler = Depends(get_terraform_handler),
):
    """
    Update a Terraform workspace.

    [https://developer.hashicorp.com/terraform/enterprise/api-docs/workspaces#update-a-workspace](https://developer.hashicorp.com/terraform/enterprise/api-docs/workspaces#update-a-workspace)
    """
    return tfe_handler.update_workspace(organization_name, workspace_name, workspace)
