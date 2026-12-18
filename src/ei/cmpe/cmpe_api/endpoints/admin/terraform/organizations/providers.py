"""
Module for /admin/terraform/organizations providers related endpoints
"""

from fastapi import APIRouter, Depends

from ei.cmpe.cmpe_api.dependencies import PaginationParameters, QParameter, get_terraform_handler
from ei.cmpe.cmpe_api.handlers import TerraformHandler
from ei.cmpe.cmpe_api.lib.terraform.schemas import Provider
from ei.cmpe.cmpe_api.orm.types import RegionStageEnum

router = APIRouter(prefix="/{organization_name}/providers")


@router.get("/", response_model=list[Provider])
def fetch_providers(
    stage: RegionStageEnum,
    organization_name: str,
    q: QParameter,
    pagination_parameters: PaginationParameters,
    tfe_handler: TerraformHandler = Depends(get_terraform_handler),
):
    """
    Fetch Terraform registry providers for an organization.

    [https://developer.hashicorp.com/terraform/enterprise/api-docs/private-registry/providers#list-terraform-registry-providers-for-an-organization](https://developer.hashicorp.com/terraform/enterprise/api-docs/private-registry/providers#list-terraform-registry-providers-for-an-organization)
    """
    terraform_response = tfe_handler.list_registry_providers(
        organization_name=organization_name, pagination_parameters=pagination_parameters, q=q
    )
    return terraform_response.data
