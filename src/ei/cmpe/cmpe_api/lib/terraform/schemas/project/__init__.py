"""
Module for the Pydantic schema for Terraform projects
"""

from ei.cmpe.cmpe_api.lib.terraform.schemas.project.base import ProjectAttributesCommon
from ei.cmpe.cmpe_api.lib.terraform.schemas.project.input import ProjectAttributesInput
from ei.cmpe.cmpe_api.lib.terraform.schemas.project.output import Project

__all__ = ["Project", "ProjectAttributesCommon", "ProjectAttributesInput"]
