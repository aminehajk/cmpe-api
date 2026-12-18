"""
Module of Terraform related Pydantic schema adapted for the application usage
"""

from ei.cmpe.cmpe_api.schemas.terraform.settings import TerraformSettingsBase
from ei.cmpe.cmpe_api.schemas.terraform.variable import (
    WorkspaceVariableAttributesCreate,
    WorkspaceVariableAttributesUpdate,
)

__all__ = ["TerraformSettingsBase", "WorkspaceVariableAttributesCreate", "WorkspaceVariableAttributesUpdate"]
