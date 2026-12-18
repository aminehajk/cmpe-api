"""
Module of definition of the handler of the application
"""

from ei.cmpe.cmpe_api.handlers.allowed_team import AllowedTeamHandler
from ei.cmpe.cmpe_api.handlers.artifact import ArtifactHandler
from ei.cmpe.cmpe_api.handlers.artifact_archive import ArtifactArchiveHandler
from ei.cmpe.cmpe_api.handlers.artifactory import ArtifactoryHandler
from ei.cmpe.cmpe_api.handlers.astro import AstroHandler
from ei.cmpe.cmpe_api.handlers.plan import PlanHandler
from ei.cmpe.cmpe_api.handlers.project import ProjectHandler
from ei.cmpe.cmpe_api.handlers.robin import RobinApplicationHandler
from ei.cmpe.cmpe_api.handlers.run import BaseRunHandler, RunHandler
from ei.cmpe.cmpe_api.handlers.service import ServiceHandler
from ei.cmpe.cmpe_api.handlers.team import AstroTeamHandler
from ei.cmpe.cmpe_api.handlers.terraform import TerraformHandler

__all__ = [
    "AllowedTeamHandler",
    "ArtifactArchiveHandler",
    "ArtifactHandler",
    "ArtifactoryHandler",
    "AstroHandler",
    "AstroTeamHandler",
    "BaseRunHandler",
    "PlanHandler",
    "ProjectHandler",
    "RobinApplicationHandler",
    "RunHandler",
    "ServiceHandler",
    "TerraformHandler",
]
