#
# Module for the Pydantic schema for Terraform meta attribute
#

from pydantic import BaseModel

from ei.cmpe.cmpe_api.lib.terraform.schemas.pagination import Pagination


class Meta(BaseModel):
    """
    Schema model describing a Terraform meta attribute :
        - pagination
    """

    pagination: Pagination | None
