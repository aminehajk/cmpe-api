#
# Module for the Pydantic schema for Terraform provider versions
#

from typing import Literal

from pydantic import Field

from ei.cmpe.cmpe_api.lib.terraform.schemas.base import TerraformAttributesDates, TerraformBase


class ProviderVersionAttributes(TerraformAttributesDates):
    """
    Schema model describing a Terraform provider version attributes :
        - created_at : date of creation of the provider version
        - update_at : date of last update of the provider version
        - version : version of the provider version
        - sensitive : boolean indicator of sensitivity of the variable
        - value : value of the variable
    """

    version: str = Field(description="Version of the provider version")


class ProviderVersion(TerraformBase):
    """
    Schema model describing a Terraform provider version with attributes :
        - id : id of the provider version
        - types : "registry-provider-versions"
        - attributes : attributes of the workspace variable
    """

    type: Literal["registry-provider-versions"] = Field(exclude=True)  # Must be "registry-provider-versions"
    attributes: ProviderVersionAttributes = Field(description="Attributes of the provider version")


class ProviderAttributes(TerraformAttributesDates):
    """
    Schema model describing a Terraform provider attributes :
        - created_at : date of creation of the provider
        - update_at : date of last update of the provider
        - name : name of the provider
    """

    name: str = Field(description="Name of the provider")


class Provider(TerraformBase):
    """
    Schema model describing a Terraform provider with attributes :
        - id : id of the provider
        - types : "registry-providers"
        - attributes : attributes of the provider
    """

    type: Literal["registry-providers"] = Field(exclude=True)  # Must be "registry-providers"
    attributes: ProviderAttributes = Field(description="Attributes of the provider")
