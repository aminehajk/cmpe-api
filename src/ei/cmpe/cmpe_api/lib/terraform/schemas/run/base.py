"""
Module for the Pydantic schema for Terraform runs
"""

from datetime import datetime
from typing import Literal

from pydantic import Field

from ei.cmpe.cmpe_api.lib.terraform.schemas.base import TerraformCreatedAt, TerraformIdBase, TerraformTypeBase
from ei.cmpe.cmpe_api.lib.terraform.schemas.run.status import RunStatus


class RunType(TerraformTypeBase):
    """
    Schema model describing only the "type" attribute of a run payload
    or response. Its value is always "runs".
    """

    type: Literal["runs"] = Field(exclude=True)  # Must be "runs"


class RunAttributes(TerraformCreatedAt):
    """
    Schema model describing a Terraform run attributes :
        - created_at : date of creation of the run
        - message : message of the run
        - status : status of the run
    """

    canceled_at: datetime | None = Field(
        alias="canceled-at", description="Date of cancellation of the entity", default=None
    )
    message: str | None = Field(description="Message of the run")
    status: RunStatus = Field(description="Status of the run")


class Run(TerraformIdBase, RunType):
    """
    Schema model describing a Terraform run with attributes :
        - id : id of the run
        - types : "runs"
    """

    attributes: RunAttributes = Field(description="Attributes of the run")

    @property
    def status(self) -> RunStatus:
        return self.attributes.status
