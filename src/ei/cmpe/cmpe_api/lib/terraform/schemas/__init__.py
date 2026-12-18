"""
Module for the Pydantic schema from Terraform entities
"""

from ei.cmpe.cmpe_api.lib.terraform.schemas.account import Account
from ei.cmpe.cmpe_api.lib.terraform.schemas.configuration import (
    ConfigurationVersion,
    ConfigurationVersionCreated,
    ConfigurationVersionStatus,
)
from ei.cmpe.cmpe_api.lib.terraform.schemas.meta import Meta
from ei.cmpe.cmpe_api.lib.terraform.schemas.organization import Organization
from ei.cmpe.cmpe_api.lib.terraform.schemas.pagination import Pagination, PaginationLinks
from ei.cmpe.cmpe_api.lib.terraform.schemas.project import Project, ProjectAttributesCommon, ProjectAttributesInput
from ei.cmpe.cmpe_api.lib.terraform.schemas.provider import Provider, ProviderVersion
from ei.cmpe.cmpe_api.lib.terraform.schemas.response import Response
from ei.cmpe.cmpe_api.lib.terraform.schemas.run import Run
from ei.cmpe.cmpe_api.lib.terraform.schemas.variable import WorkspaceVariable, WorkspaceVariableAttributesInput
from ei.cmpe.cmpe_api.lib.terraform.schemas.workspace import WorkspaceAttributesInput, WorkspaceOutput

__all__ = [
    "Account",
    "ConfigurationVersion",
    "ConfigurationVersionCreated",
    "ConfigurationVersionStatus",
    "Meta",
    "Organization",
    "Pagination",
    "PaginationLinks",
    "Project",
    "ProjectAttributesCommon",
    "ProjectAttributesInput",
    "Provider",
    "ProviderVersion",
    "Response",
    "Run",
    "WorkspaceAttributesInput",
    "WorkspaceOutput",
    "WorkspaceVariable",
    "WorkspaceVariableAttributesInput",
]
