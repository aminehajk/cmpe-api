#
# Module for the Pydantic schema for Terraform configuration version commit informations
#
from pydantic import Field

from ei.cmpe.cmpe_api.lib.terraform.schemas.configuration.configuration import (
    ConfigurationVersion,
    ConfigurationVersionAttributes,
)


class ConfigurationVersionCreatedAttributes(ConfigurationVersionAttributes):
    """
    Schema model describing a Terraform configuration version attributes :
        - status : status of the configuration version
        - upload_url : upload url of the configuration version
    """

    upload_url: str = Field(alias="upload-url", description="Upload url of the configuration version")


class ConfigurationVersionCreated(ConfigurationVersion):
    """
    Schema model describing a Terraform configuration version with attributes :
        - id : id of the configuration version
        - types : "configuration-versions"
        - attributes : attributes of the configuration version
    """

    attributes: ConfigurationVersionCreatedAttributes = Field(description="Attributes of the configuration version")

    @property
    def upload_url(self) -> str:
        return self.attributes.upload_url
