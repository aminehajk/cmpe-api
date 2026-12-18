"""
Module for the Pydantic schema for Terraform workspace variables
"""

from ei.cmpe.cmpe_api.lib.terraform.schemas.variable.input import WorkspaceVariableAttributesInput
from ei.cmpe.cmpe_api.lib.terraform.schemas.variable.output import WorkspaceVariable

__all__ = ["WorkspaceVariable", "WorkspaceVariableAttributesInput"]
