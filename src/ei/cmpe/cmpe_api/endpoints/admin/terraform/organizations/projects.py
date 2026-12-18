"""
Module for /admin/terraform/organizations projects related endpoints
"""

from fastapi import APIRouter, Depends

from ei.cmpe.cmpe_api.dependencies import PaginationParameters, QParameter, get_terraform_handler
from ei.cmpe.cmpe_api.handlers import TerraformHandler
from ei.cmpe.cmpe_api.lib.terraform.schemas import Project, ProjectAttributesCommon
from ei.cmpe.cmpe_api.orm.types import RegionStageEnum

router = APIRouter(prefix="/{organization_name}/projects")


@router.get("/", response_model=list[Project])
def fetch_projects(
    stage: RegionStageEnum,
    organization_name: str,
    q: QParameter,
    pagination_parameters: PaginationParameters,
    tfe_handler: TerraformHandler = Depends(get_terraform_handler),
):
    """
    Fetch Terraform projects

    [https://developer.hashicorp.com/terraform/enterprise/api-docs/projects#list-projects](https://developer.hashicorp.com/terraform/enterprise/api-docs/projects#list-projects)
    """
    terraform_response = tfe_handler.list_projects(
        organization_name=organization_name, pagination_parameters=pagination_parameters, q=q
    )
    return terraform_response.data


@router.post("/", response_model=Project)
def create_project(
    stage: RegionStageEnum,
    organization_name: str,
    project: ProjectAttributesCommon,
    tfe_handler: TerraformHandler = Depends(get_terraform_handler),
):
    """
    Create a Terraform project

    [https://developer.hashicorp.com/terraform/enterprise/api-docs/projects#create-a-project](https://developer.hashicorp.com/terraform/enterprise/api-docs/projects#create-a-project)
    """
    terraform_response = tfe_handler.create_project(organization_name=organization_name, payload=project)
    return terraform_response
