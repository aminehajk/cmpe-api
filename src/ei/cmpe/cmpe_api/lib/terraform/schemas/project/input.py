"""
Module for the Pydantic schema for Terraform projects used as input / payload
"""

from pydantic import Field

from ei.cmpe.cmpe_api.lib.terraform.schemas.project.base import NAME_REGEX, ProjectAttributesCommon


class ProjectAttributesInput(ProjectAttributesCommon):
    """
    Schema model describing a Terraform project attributes, with each
    attribute optional :
        - name : name of the project
        - description: description of the project
    """

    name: str | None = Field(  # type: ignore[assignment]
        description="Name of the project", min_length=3, max_length=40, pattern=NAME_REGEX, default=None
    )
