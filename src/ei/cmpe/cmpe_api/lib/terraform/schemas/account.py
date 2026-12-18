#
# Module for the Pydantic schema for Terraform account
#

from typing import Literal

from pydantic import BaseModel, Field

from ei.cmpe.cmpe_api.lib.terraform.schemas.base import TerraformBase


class AccountAttributes(BaseModel):
    """
    Schema model describing a Terraform account attributes :
        - username : username of the account
        - email : email of the account
    """

    username: str = Field(description="Username of the account")
    email: str = Field(description="Email of the account")


class Account(TerraformBase):
    """
    Schema model describing a Terraform account with attributes :
        - id : id of the account
        - types : "users"
        - attributes : attributes of the account
    """

    type: Literal["users"] = Field(exclude=True)  # Must be "users"
    attributes: AccountAttributes = Field(description="Attributes of the account variable")
