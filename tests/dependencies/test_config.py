"""
Test module for TerraformSettings related dependencies
"""

from ei.cmpe.cmpe_api.config.settings import TerraformSettings
from ei.cmpe.cmpe_api.dependencies.config import get_tf_settings


def test_get_tf_settings():
    terraform_settings_getter = get_tf_settings()
    assert isinstance(next(terraform_settings_getter), TerraformSettings)
