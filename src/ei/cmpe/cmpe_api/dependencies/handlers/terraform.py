"""
Module of dependencies for the Terraform Handler
"""

from collections.abc import Generator
from typing import Annotated

from fastapi import Depends

from ei.cmpe.cmpe_api.config.settings import TerraformSettings
from ei.cmpe.cmpe_api.dependencies.config import get_tf_settings
from ei.cmpe.cmpe_api.handlers import TerraformHandler
from ei.cmpe.cmpe_api.orm.types import RegionStageEnum


def get_terraform_handler(
    stage: RegionStageEnum, terraform_settings: Annotated[TerraformSettings, Depends(get_tf_settings)]
) -> Generator[TerraformHandler, None, None]:
    tf_settings = terraform_settings.get(stage)
    yield TerraformHandler(url=tf_settings.URL)  # type: ignore[arg-type]
