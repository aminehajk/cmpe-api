"""
Test module for TerraformHandler related dependencies
"""

from ei.cmpe.cmpe_api.dependencies.handlers import get_terraform_handler
from ei.cmpe.cmpe_api.handlers import TerraformHandler


def test_get_terraform_handler(stage, terraform_settings):
    terraform_handler_getter = get_terraform_handler(stage=stage, terraform_settings=terraform_settings)
    assert isinstance(next(terraform_handler_getter), TerraformHandler)
