"""
Module of dependencies for the various handlers
"""

from ei.cmpe.cmpe_api.dependencies.handlers.allowed_team import get_allowed_team_handler
from ei.cmpe.cmpe_api.dependencies.handlers.artifact import get_artifact_handler
from ei.cmpe.cmpe_api.dependencies.handlers.artifact_archive import get_artifact_archive_handler
from ei.cmpe.cmpe_api.dependencies.handlers.artifactory import get_artifactory_handler
from ei.cmpe.cmpe_api.dependencies.handlers.astro import get_astro_handler, get_astro_team_handler
from ei.cmpe.cmpe_api.dependencies.handlers.plan import get_plan_handler
from ei.cmpe.cmpe_api.dependencies.handlers.project import get_project_handler
from ei.cmpe.cmpe_api.dependencies.handlers.robin import get_robin_application_handler
from ei.cmpe.cmpe_api.dependencies.handlers.run import get_base_run_handler, get_run_handler
from ei.cmpe.cmpe_api.dependencies.handlers.service import get_service_handler
from ei.cmpe.cmpe_api.dependencies.handlers.terraform import get_terraform_handler

__all__ = [
    "get_allowed_team_handler",
    "get_artifact_archive_handler",
    "get_artifact_handler",
    "get_artifactory_handler",
    "get_astro_handler",
    "get_astro_team_handler",
    "get_base_run_handler",
    "get_plan_handler",
    "get_project_handler",
    "get_robin_application_handler",
    "get_run_handler",
    "get_service_handler",
    "get_terraform_handler",
]
