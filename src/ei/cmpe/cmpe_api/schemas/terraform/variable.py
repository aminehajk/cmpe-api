"""
Module for the Pydantic schema for Terraform workspace variables used in the API
"""

from typing import Literal

from pydantic import BaseModel, Field


class WorkspaceVariableAttributesUpdate(BaseModel):
    description: str | None = Field(description="Description of the workspace variable", default="")
    hcl: bool = Field(description="Boolean indicator of the workspace variable hcl status", default=False)
    sensitive: bool = Field(description="Boolean indicator of sensitivity of the workspace variable", default=False)
    value: str = Field(description="Value of the workspace variable", default="")


class WorkspaceVariableAttributesCreate(WorkspaceVariableAttributesUpdate):
    """
    Schema model describing a Terraform workspace variable, mainly used for creation,
    with attributes :
        - service : name of the service that will be used as prefix of the variable key
        - name : name of the workspace variable
        - category : whether this is a terraform or environment variable
        - description : description of the workspace variable
        - hcl : boolean indicator of the workspace variable hcl status
        - sensitive : boolean indicator of sentivity of the workspace variable
        - value : value of the workspace variable
    """

    service: str = Field(description="Name of the service that will be used as prefix of the variable key")
    name: str = Field(description="Name of the workspace variable")
    category: Literal["env", "terraform"] = Field(
        description="Whether this is a Terraform or environment variable.", default="terraform"
    )
