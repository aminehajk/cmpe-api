"""
Module definition of the CRUD classes related to the models
"""

from ei.cmpe.cmpe_api.orm.crud.allowed_team import AllowedTeamCRUD
from ei.cmpe.cmpe_api.orm.crud.artifact import ArtifactCRUD
from ei.cmpe.cmpe_api.orm.crud.artifact_archive import ArtifactArchiveCRUD
from ei.cmpe.cmpe_api.orm.crud.plan import PlanCRUD
from ei.cmpe.cmpe_api.orm.crud.plan_service import PlanServiceCRUD
from ei.cmpe.cmpe_api.orm.crud.project import ProjectCRUD
from ei.cmpe.cmpe_api.orm.crud.robin_application import RobinApplicationCRUD
from ei.cmpe.cmpe_api.orm.crud.run import RunCRUD
from ei.cmpe.cmpe_api.orm.crud.service import ServiceCRUD
from ei.cmpe.cmpe_api.orm.crud.team import AstroTeamCRUD
from ei.cmpe.cmpe_api.orm.crud.team_to_service import TeamToServiceCRUD

__all__ = [
    "AllowedTeamCRUD",
    "ArtifactArchiveCRUD",
    "ArtifactCRUD",
    "AstroTeamCRUD",
    "PlanCRUD",
    "PlanServiceCRUD",
    "ProjectCRUD",
    "RobinApplicationCRUD",
    "RunCRUD",
    "ServiceCRUD",
    "TeamToServiceCRUD",
]
