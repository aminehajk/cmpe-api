"""
Module for the Pydantic schema for Terraform workspaces output
"""

from typing import Literal

from pydantic import Field

from ei.cmpe.cmpe_api.lib.terraform.schemas.base import TerraformBase
from ei.cmpe.cmpe_api.lib.terraform.schemas.workspace.base import WorkspaceAttributesCommon


class WorkspaceOutput(TerraformBase):
    """
    Schema model describing a Terraform workspace with attributes :
        - id : id of the workspace
        - types : "workspaces"
        - attributes : attributes of the workspace
    """

    type: Literal["workspaces"] = Field(exclude=True)  # Must be "workspaces"
    attributes: WorkspaceAttributesCommon = Field(description="Attributes of the workspace")

    @property
    def locked(self) -> bool | None:
        return self.attributes.locked
