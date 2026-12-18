"""
Module for the Pydantic schema for Terraform workspace variables
used as input / payload
"""

from typing import Literal

from pydantic import Field

from ei.cmpe.cmpe_api.lib.terraform.schemas.variable.base import KEY_REGEX, WorkspaceVariableAttributesCommon


class WorkspaceVariableAttributesInput(WorkspaceVariableAttributesCommon):
    """
    Schema model describing a Terraform workspace variable attributes used for
    input or payload:
        - category: boolean indicator, whether the variable is a Terraform or
        environment variable
        - description : description of the variable
        - hcl : boolean indicator of the variable hcl status
        - key : key of the variable
        - sensitive : boolean indicator of sensitivity of the variable
        - value : value of the variable
    """

    category: Literal["terraform", "env"] | None = Field(  # type: ignore[assignment]
        description="Whether this is a Terraform or environment variable.", default=None
    )
    description: str | None = Field(description="Description of the workspace variable", default=None)
    hcl: bool | None = Field(  # type: ignore[assignment]
        description="Boolean indicator of the workspace variable hcl status", default=None
    )
    key: str | None = Field(  # type: ignore[assignment]
        description="Key of the workspace variable", pattern=KEY_REGEX, default=None
    )
    sensitive: bool | None = Field(  # type: ignore[assignment]
        description="Boolean indicator of sensitivity of the workspace variable", default=None
    )
    value: str | None = Field(description="Value of the workspace variable", default=None)
