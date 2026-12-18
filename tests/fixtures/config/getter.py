"""
Test fixtures related to the config settings getters
"""

from pytest import fixture

from ei.cmpe.cmpe_api.config import get_terraform_settings
from ei.cmpe.cmpe_api.config.settings import TerraformSettings


@fixture
def terraform_settings(clear_get_settings_cache) -> TerraformSettings:
    terraform_settings = get_terraform_settings()
    yield terraform_settings
