"""
Module for /admin/terraform/organizations endpoints
"""

from fastapi import APIRouter, Depends

from ei.cmpe.cmpe_api.dependencies import (
    PaginationParameters,
    QEmailParameter,
    QNameParameter,
    QParameter,
    get_terraform_handler,
)
from ei.cmpe.cmpe_api.handlers import TerraformHandler
from ei.cmpe.cmpe_api.lib.terraform.schemas import Organization
from ei.cmpe.cmpe_api.orm.types import RegionStageEnum

router = APIRouter()


@router.get("/", response_model=list[Organization])
def fetch_organizations(
    stage: RegionStageEnum,
    q: QParameter,
    q_email: QEmailParameter,
    q_name: QNameParameter,
    pagination_parameters: PaginationParameters,
    tfe_handler: TerraformHandler = Depends(get_terraform_handler),
):
    """
    Fetch Terraform organizations.

    [https://developer.hashicorp.com/terraform/enterprise/api-docs/organizations#list-organizations](https://developer.hashicorp.com/terraform/enterprise/api-docs/organizations#list-organizations)
    """
    terraform_response = tfe_handler.list_organizations(pagination_parameters, q=q, q_email=q_email, q_name=q_name)
    return terraform_response.data


@router.get("/{organization_name}", response_model=Organization)
def get_organization(
    stage: RegionStageEnum, organization_name: str, tfe_handler: TerraformHandler = Depends(get_terraform_handler)
):
    """
    Get a Terraform organization.
    """
    return tfe_handler.get_organization(organization_name)
