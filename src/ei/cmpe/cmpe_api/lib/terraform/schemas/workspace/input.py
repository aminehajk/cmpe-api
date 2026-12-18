"""
Module for the Pydantic schema for Terraform workspaces used as input / payload
"""

from typing import Literal

from pydantic import BaseModel

from ei.cmpe.cmpe_api.lib.terraform.schemas.workspace.base import WorkspaceDescription, WorkspaceName


class WorkspaceAttributesInput(WorkspaceDescription, WorkspaceName):
    """
    Schema model describing a Terraform workspace attributes, for input :
        - name : name of the project
        - description: description of the project
    """


class ProjectRelationshipData(BaseModel):
    type: Literal["projects"]
    id: str


class ProjectRelationship(BaseModel):
    data: ProjectRelationshipData


class Relationship(BaseModel):
    project: ProjectRelationship
