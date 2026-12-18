"""
Module for /admin/terraform/configuration-versions endpoints
"""

from fastapi import APIRouter, Depends

from ei.cmpe.cmpe_api.dependencies import get_terraform_handler
from ei.cmpe.cmpe_api.handlers import TerraformHandler
from ei.cmpe.cmpe_api.lib.terraform.schemas import ConfigurationVersion
from ei.cmpe.cmpe_api.orm.types import RegionStageEnum

router = APIRouter(prefix="/configuration-versions")


@router.get("/{configuration_version_id}", response_model=ConfigurationVersion)
def get_configuration_version(
    stage: RegionStageEnum,
    configuration_version_id: str,
    tfe_handler: TerraformHandler = Depends(get_terraform_handler),
):
    """
    Get a Terraform workspace.
    """
    return tfe_handler.get_configuration_version(configuration_version_id)
