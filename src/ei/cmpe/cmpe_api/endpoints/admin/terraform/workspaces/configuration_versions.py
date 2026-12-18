"""
Module for /admin/terraform/workspaces/.../configuration-versions endpoints
"""

from fastapi import APIRouter, Depends

from ei.cmpe.cmpe_api.dependencies import PaginationParameters, get_terraform_handler
from ei.cmpe.cmpe_api.handlers import TerraformHandler
from ei.cmpe.cmpe_api.lib.terraform.schemas import ConfigurationVersion
from ei.cmpe.cmpe_api.orm.types import RegionStageEnum

router = APIRouter(prefix="/{workspace_id}/configuration-versions")


@router.get("/", response_model=list[ConfigurationVersion])
def fetch_configuration_versions(
    stage: RegionStageEnum,
    workspace_id: str,
    pagination_parameters: PaginationParameters,
    tfe_handler: TerraformHandler = Depends(get_terraform_handler),
):
    """
    Fetch Terraform workspace configuration versions

    [https://developer.hashicorp.com/terraform/enterprise/api-docs/configuration-versions#list-configuration-versions](https://developer.hashicorp.com/terraform/enterprise/api-docs/configuration-versions#list-configuration-versions)
    """
    terraform_response = tfe_handler.list_configuration_versions(workspace_id, pagination_parameters)
    return terraform_response.data
