"""
Definition of the abstract Pydantic Model of a Terraform Response
"""

from typing import Generic, TypeVar

from pydantic import BaseModel, Field

from ei.cmpe.cmpe_api.lib.terraform.schemas.meta import Meta
from ei.cmpe.cmpe_api.lib.terraform.schemas.pagination import PaginationLinks

Schema = TypeVar("Schema")


class Response(BaseModel, Generic[Schema]):
    data: Schema
    links: PaginationLinks | None = None
    metadata: Meta | None = Field(alias="meta", default=None)
