"""
Module for the Pydantic schema for Terraform entities
"""

from datetime import datetime
from typing import TypeVar

from pydantic import BaseModel, Field

Schema = TypeVar("Schema")


class TerraformIdBase(BaseModel):
    """
    Schema model describing a Terraform entity "id" attribute :
        - id : id of the terraform entity
    """

    id: str = Field(description="Id of the entity")


class TerraformTypeBase(BaseModel):
    """
    Schema model describing a Terraform entity "type" attribute
        - type : type of the terraform entity
    """

    type: str = Field(description="Type of the entity")


class TerraformBase(TerraformTypeBase):
    """
    Schema model describing a Terraform entity with attribute :
        - id : id of the terraform entity
        - type : type of the terraform entity
    """

    id: str = Field(description="Id of the entity")


class TerraformCreatedAt(BaseModel):
    created_at: datetime = Field(
        alias="created-at",
        description="Date of creation of the entity",
    )


class TerraformAttributesDates(TerraformCreatedAt):
    updated_at: datetime = Field(alias="updated-at", description="Date of last update of the entity")
