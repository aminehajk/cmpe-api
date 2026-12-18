"""
Base module for the Pydantic schema for Terraform projects
"""

from typing import Literal

from pydantic import BaseModel, Field

from ei.cmpe.cmpe_api.lib.terraform.schemas.base import TerraformTypeBase

NAME_REGEX = r"^([a-zA-Z]|\d|_|-)([a-zA-Z]|\d|_|-|\s)*([a-zA-Z]|\d|_|-)$"


class ProjectType(TerraformTypeBase):
    """
    Schema model describing only the "type" attribute of a project payload
    or response. Its value is always "projects".
    """

    type: Literal["projects"] = Field(exclude=True)  # Must be "projects"


class ProjectAttributesCommon(BaseModel):
    """
    Schema model describing a Terraform project attributes :
        - name : name of the project
        - description: description of the project
    """

    name: str = Field(description="Name of the project", min_length=3, max_length=40, pattern=NAME_REGEX)
    description: str | None = Field(description="Description of the project", default=None)
