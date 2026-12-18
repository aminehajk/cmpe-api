"""
Base module for the Pydantic schema for Terraform projects
"""

from pydantic import Field

from ei.cmpe.cmpe_api.lib.terraform.schemas.base import TerraformIdBase
from ei.cmpe.cmpe_api.lib.terraform.schemas.project.base import ProjectAttributesCommon, ProjectType


class Project(TerraformIdBase, ProjectType):
    """
    Schema model describing a Terraform project with attributes :
        - id : id of the project
        - type : "projects"
        - attributes : attributes of the project
    """

    attributes: ProjectAttributesCommon = Field(description="Attributes of the project")
