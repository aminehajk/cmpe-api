"""
Module of definition of Pydantic schema of the application
"""

from ei.cmpe.cmpe_api.schemas.allowed_team import AllowedTeamBase as AllowedTeamWrite
from ei.cmpe.cmpe_api.schemas.allowed_team import AllowedTeamRead
from ei.cmpe.cmpe_api.schemas.artifact import ArtifactBaseRead, ArtifactRead, ArtifactWrite
from ei.cmpe.cmpe_api.schemas.artifact_archive import ArtifactArchiveBaseRead, ArtifactArchiveRead, ArtifactArchiveWrite
from ei.cmpe.cmpe_api.schemas.enum import ArtifactFileEnum
from ei.cmpe.cmpe_api.schemas.plan import PlanForm, PlanRead, PlanReadBase, PlanWrite
from ei.cmpe.cmpe_api.schemas.plan_service import PlanServiceBase, PlanServiceRead, PlanServiceWrite
from ei.cmpe.cmpe_api.schemas.project import ProjectBase as ProjectWrite
from ei.cmpe.cmpe_api.schemas.project import ProjectRead, UserProjectRead
from ei.cmpe.cmpe_api.schemas.robin import RobinBase as RobinWrite
from ei.cmpe.cmpe_api.schemas.robin import RobinRead
from ei.cmpe.cmpe_api.schemas.run import RunRead, RunWrite
from ei.cmpe.cmpe_api.schemas.service import ArtifactForm, ServiceRead, ServiceVariable, ServiceWrite, UserServiceRead
from ei.cmpe.cmpe_api.schemas.settings import SettingsBase
from ei.cmpe.cmpe_api.schemas.team import AstroTeamBase as AstroTeamWrite
from ei.cmpe.cmpe_api.schemas.team import AstroTeamRead
from ei.cmpe.cmpe_api.schemas.team_to_service import TeamToServiceTeamOnlyRead
from ei.cmpe.cmpe_api.schemas.terraform import (
    TerraformSettingsBase,
    WorkspaceVariableAttributesCreate,
    WorkspaceVariableAttributesUpdate,
)
from ei.cmpe.cmpe_api.schemas.user import User, UserContext

__all__ = [
    "AllowedTeamRead",
    "AllowedTeamWrite",
    "ArtifactArchiveBaseRead",
    "ArtifactArchiveRead",
    "ArtifactArchiveWrite",
    "ArtifactBaseRead",
    "ArtifactFileEnum",
    "ArtifactForm",
    "ArtifactRead",
    "ArtifactWrite",
    "AstroTeamRead",
    "AstroTeamWrite",
    "PlanForm",
    "PlanRead",
    "PlanReadBase",
    "PlanServiceBase",
    "PlanServiceRead",
    "PlanServiceWrite",
    "PlanWrite",
    "ProjectRead",
    "ProjectWrite",
    "RobinRead",
    "RobinWrite",
    "RunRead",
    "RunWrite",
    "ServiceRead",
    "ServiceVariable",
    "ServiceWrite",
    "SettingsBase",
    "TeamToServiceTeamOnlyRead",
    "TerraformSettingsBase",
    "User",
    "UserContext",
    "UserProjectRead",
    "UserServiceRead",
    "WorkspaceVariableAttributesCreate",
    "WorkspaceVariableAttributesUpdate",
]
