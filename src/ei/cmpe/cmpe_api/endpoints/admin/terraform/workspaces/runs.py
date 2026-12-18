"""
Module for /admin/terraform/workspaces/.../runs endpoints
"""

from fastapi import APIRouter, Depends

from ei.cmpe.cmpe_api.dependencies import PaginationParameters, get_terraform_handler
from ei.cmpe.cmpe_api.handlers import TerraformHandler
from ei.cmpe.cmpe_api.lib.terraform.schemas import Run
from ei.cmpe.cmpe_api.orm.types import RegionStageEnum

router = APIRouter(prefix="/{workspace_id}/runs")


@router.get("/", response_model=list[Run])
def fetch_runs(
    stage: RegionStageEnum,
    workspace_id: str,
    pagination_parameters: PaginationParameters,
    tfe_handler: TerraformHandler = Depends(get_terraform_handler),
):
    """
    Fetch Terraform workspace runs

    [https://developer.hashicorp.com/terraform/enterprise/api-docs/run#list-runs-in-a-workspace](https://developer.hashicorp.com/terraform/enterprise/api-docs/run#list-runs-in-a-workspace)
    """
    terraform_response = tfe_handler.list_runs(workspace_id, pagination_parameters)
    return terraform_response.data
