#
# Module for the Pydantic schema for Terraform organizations
#
from typing import Literal

from pydantic import Field

from ei.cmpe.cmpe_api.lib.terraform.schemas.base import TerraformBase, TerraformCreatedAt


class OrganizationAttributes(TerraformCreatedAt):
    """
    Schema model describing a Terraform organization attributes :
        - name : name of the project
        - description: description of the project
    """

    email: str = Field(description="Email of the owner of the organization")
    name: str = Field(description="Name of the organization")


class Organization(TerraformBase):
    """
    Schema model describing a Terraform organization with attributes :
        - id : id of the organization
        - types : "organizations"
    """

    type: Literal["organizations"] = Field(exclude=True)  # Must be "organizations"
    attributes: OrganizationAttributes = Field(description="Description of the organization")
