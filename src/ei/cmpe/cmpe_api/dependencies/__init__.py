"""
Module of definition of the dependencies
"""

from ei.cmpe.cmpe_api.dependencies.config import get_tf_settings
from ei.cmpe.cmpe_api.dependencies.connectors import get_artifactory_connector, get_astro_connector, get_vault
from ei.cmpe.cmpe_api.dependencies.database import get_db
from ei.cmpe.cmpe_api.dependencies.handlers import (
    get_allowed_team_handler,
    get_artifact_archive_handler,
    get_artifact_handler,
    get_artifactory_handler,
    get_astro_handler,
    get_astro_team_handler,
    get_base_run_handler,
    get_plan_handler,
    get_project_handler,
    get_robin_application_handler,
    get_run_handler,
    get_service_handler,
    get_terraform_handler,
)
from ei.cmpe.cmpe_api.dependencies.params import PaginationParameters, QEmailParameter, QNameParameter, QParameter
from ei.cmpe.cmpe_api.dependencies.security import SecurityHandler, admin_authorization, user_authorization

__all__ = [
    "PaginationParameters",
    "QEmailParameter",
    "QNameParameter",
    "QParameter",
    "SecurityHandler",
    "admin_authorization",
    "get_allowed_team_handler",
    "get_artifact_archive_handler",
    "get_artifact_handler",
    "get_artifactory_connector",
    "get_artifactory_handler",
    "get_astro_connector",
    "get_astro_handler",
    "get_astro_team_handler",
    "get_base_run_handler",
    "get_db",
    "get_plan_handler",
    "get_project_handler",
    "get_robin_application_handler",
    "get_run_handler",
    "get_service_handler",
    "get_terraform_handler",
    "get_tf_settings",
    "get_vault",
    "user_authorization",
]
