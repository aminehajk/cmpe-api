"""
Module for the Pydantic schema for Terraform workspaces
"""

from ei.cmpe.cmpe_api.lib.terraform.schemas.workspace.input import WorkspaceAttributesInput
from ei.cmpe.cmpe_api.lib.terraform.schemas.workspace.output import WorkspaceOutput

__all__ = ["WorkspaceAttributesInput", "WorkspaceOutput"]
