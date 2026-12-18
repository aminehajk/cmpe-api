"""
Module for the base Pydantic schema for Terraform workspace's attributes
"""

from pydantic import BaseModel, Field

# Key must begin with a letter or underscore and can only contain letters,
# numbers, hyphens or underscores
KEY_REGEX = r"^([a-zA-Z]|\d|-|_)+$"


class WorkspaceName(BaseModel):
    """
    Schema model describing only the "name" attribute of a workspace
    payload or response.
    The "name" is the name of the workspace
    """

    name: str = Field(description="Name of the workspace", default="", pattern=KEY_REGEX)


class WorkspaceDescription(BaseModel):
    """
    Schema model describing only the "description" attribute of a workspace
    payload or response
    The "description" is the description of the workspace
    """

    description: str | None = Field(description="Description of the workspace", default=None)
