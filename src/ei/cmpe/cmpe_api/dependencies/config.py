"""
Module for defining config related dependencies
"""

from collections.abc import Generator

from ei.cmpe.cmpe_api.config import get_terraform_settings
from ei.cmpe.cmpe_api.config.settings import TerraformSettings


def get_tf_settings() -> Generator[TerraformSettings, None, None]:
    yield get_terraform_settings()
