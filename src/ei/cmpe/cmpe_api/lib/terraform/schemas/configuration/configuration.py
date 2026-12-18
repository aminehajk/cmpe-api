#
# Module for the Pydantic schema for Terraform configuration versions
#
from enum import Enum
from typing import Literal

from pydantic import BaseModel, Field

from ei.cmpe.cmpe_api.lib.terraform.schemas.base import TerraformBase


class ConfigurationVersionStatus(Enum):
    PENDING = "pending"
    FETCHING = "fetching"
    UPLOADED = "uploaded"
    ARCHIVED = "archived"
    ERRORED = "errored"
    BACKING_DATA_PERMANENTLY_DELETED = "backing_data_permanently_deleted"
    BACKING_DATA_SOFT_DELETED = "backing_data_soft_deleted"


class ConfigurationVersionAttributes(BaseModel):
    """
    Schema model describing a Terraform configuration version attributes :
        - status : status of the configuration version
    """

    status: ConfigurationVersionStatus = Field(description="Status of the configuration version")


class ConfigurationVersion(TerraformBase):
    """
    Schema model describing a Terraform configuration version with attributes :
        - id : id of the configuration version
        - types : "configuration-versions"
        - attributes : attributes of the configuration version
    """

    type: Literal["configuration-versions"] = Field(exclude=True)  # Must be "configuration-versions"
    attributes: ConfigurationVersionAttributes = Field(description="Attributes of the configuration version")

    @property
    def status(self) -> ConfigurationVersionStatus:
        return self.attributes.status
