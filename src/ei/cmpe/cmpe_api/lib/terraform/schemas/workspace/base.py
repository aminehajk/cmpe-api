"""
Module for the base Pydantic schema for Terraform workspaces
"""

from typing import Literal

from pydantic import Field

from ei.cmpe.cmpe_api.lib.terraform.schemas.base import TerraformAttributesDates, TerraformTypeBase
from ei.cmpe.cmpe_api.lib.terraform.schemas.workspace.attributes import WorkspaceDescription, WorkspaceName


class WorkspaceType(TerraformTypeBase):
    """
    Schema model describing only the "type" attribute of a workspace
    payload or response. Its value is always "workspaces".
    """

    type: Literal["workspaces"] = Field(exclude=True)  # Must be "workspaces"


class WorkspaceAttributesCommon(WorkspaceDescription, WorkspaceName, TerraformAttributesDates):
    """
    Schema model describing a Terraform workspace attributes :
        - created_at : date of creation of the workspace
        - description : description of the workspace
        - locked : locked status of the workspace
        - name : name of the workspace
        - update_at: date of last update of the workspace
    """

    locked: bool | None = Field(description="Locked status of the workspace", default=None)
