"""
Module of the definition of various enum types used in models
"""

from enum import Enum


class DeploymentStatusEnum(str, Enum):
    CreationInProgress = "CreationInProgress"
    UpdateInProgress = "UpdateInProgress"
    Finished = "Finished"


class PlatformEnum(str, Enum):
    BAREMETAL = "BareMetal"
    CONTAINER = "container"
    VIRTUAL_MACHINE = "Virtual machine"
    CONFIG = "Config"


class ProjectTypeEnum(str, Enum):
    ROBIN = "ROBIN"
    TEAM = "TEAM"
    DEVSERVER = "DEVSERVER"


class CategoryEnum(str, Enum):
    COMPUTE = "Compute"
    DATABASE = "Database"
    NETWORK = "Network"
    SECURITY = "Security"
    STORAGE = "Storage"


class RegionStageEnum(str, Enum):
    SDEV = "SDEV"
    SSIT = "SSIT"
    DSIT = "DSIT"
    LUAT = "LUAT"
    SUAT = "SUAT"
    DUAT = "DUAT"
    SPRD = "SPRD"
    LPRD = "LPRD"

    def get_stage(self) -> "StageEnum":
        mapping = {
            "SDEV": StageEnum.DEV,
            "SSIT": StageEnum.SIT,
            "DSIT": StageEnum.SIT,
            "LUAT": StageEnum.UAT,
            "SUAT": StageEnum.UAT,
            "DUAT": StageEnum.UAT,
            "SPRD": StageEnum.PRD,
            "LPRD": StageEnum.PRD,
        }
        return mapping[self]


class StageEnum(str, Enum):
    DEV = "DEV"
    SIT = "SIT"
    UAT = "UAT"
    PRD = "PRD"


class RunTypeEnum(str, Enum):
    APPLY = "apply"
    DESTROY = "destroy"


class ToolEnum(str, Enum):
    ANSIBLE = "Ansible"
    ARIA_AUTOMATION = "ARIA AUTOMATION"
    HELM = "Helm"
    TERRAFORM = "TERRAFORM"
