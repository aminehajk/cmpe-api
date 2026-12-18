"""
Module for the Pydantic schema for Terraform workspace variables
used as output / response
"""

from pydantic import Field

from ei.cmpe.cmpe_api.lib.terraform.schemas.base import TerraformIdBase
from ei.cmpe.cmpe_api.lib.terraform.schemas.variable.base import (
    WorkspaceVariableAttributesCommon,
    WorkspaceVariableType,
)


class WorkspaceVariable(TerraformIdBase, WorkspaceVariableType):
    """
    Schema model describing a Terraform workspace variable with attributes :
        - id : id of the workspace variable
        - type : "vars"
        - attributes : attributes of the workspace variable
    """

    attributes: WorkspaceVariableAttributesCommon = Field(description="Attributes of the workspace variable")

    @property
    def hcl(self) -> bool:
        return self.attributes.hcl

    @property
    def key(self) -> str:
        return self.attributes.key

    @property
    def value(self) -> str | None:
        return self.attributes.value
