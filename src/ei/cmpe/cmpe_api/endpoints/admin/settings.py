"""
Module of definition of endpoints /admin/settings
"""

from fastapi import APIRouter, Depends, status

from ei.cmpe.cmpe_api.config.getter import get_settings
from ei.cmpe.cmpe_api.config.settings import TerraformSettings
from ei.cmpe.cmpe_api.dependencies.config import get_tf_settings
from ei.cmpe.cmpe_api.schemas import SettingsBase

router = APIRouter(prefix="/settings")


@router.get("/", response_model=SettingsBase, status_code=status.HTTP_200_OK)
def get_app_settings():
    """
    Fetch the configuration of the application
    """
    return get_settings()


@router.get("/terraform", status_code=status.HTTP_200_OK)
def get_terraform_app_settings(terraform_settings: TerraformSettings = Depends(get_tf_settings)):
    """
    Fetch the terraform configuration of the application
    """
    return terraform_settings
