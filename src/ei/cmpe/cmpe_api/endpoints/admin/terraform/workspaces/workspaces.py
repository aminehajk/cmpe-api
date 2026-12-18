"""
Module for /admin/terraform/workspaces endpoints
"""

from fastapi import APIRouter, Depends

from ei.cmpe.cmpe_api.dependencies import get_terraform_handler
from ei.cmpe.cmpe_api.handlers import TerraformHandler
from ei.cmpe.cmpe_api.lib.terraform.schemas import WorkspaceAttributesInput, WorkspaceOutput
from ei.cmpe.cmpe_api.orm.types import RegionStageEnum

router = APIRouter()


@router.get("/{workspace_id}", response_model=WorkspaceOutput)
def get_workspace(
    stage: RegionStageEnum, workspace_id: str, tfe_handler: TerraformHandler = Depends(get_terraform_handler)
):
    """
    Get a Terraform workspace.

    [https://developer.hashicorp.com/terraform/enterprise/api-docs/workspaces#show-workspace](https://developer.hashicorp.com/terraform/enterprise/api-docs/workspaces#show-workspace)
    """
    return tfe_handler.get_workspace_from_id(workspace_id)


@router.put("/{workspace_id}", response_model=WorkspaceOutput)
def update_workspace(
    stage: RegionStageEnum,
    workspace_id: str,
    workspace: WorkspaceAttributesInput,
    tfe_handler: TerraformHandler = Depends(get_terraform_handler),
):
    """
    Update a Terraform Workspace.

    [https://developer.hashicorp.com/terraform/enterprise/api-docs/workspaces#update-a-workspace](https://developer.hashicorp.com/terraform/enterprise/api-docs/workspaces#update-a-workspace)
    """
    return tfe_handler.update_workspace_from_id(workspace_id=workspace_id, payload=workspace)
