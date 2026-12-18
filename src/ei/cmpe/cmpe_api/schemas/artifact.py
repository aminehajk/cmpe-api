"""
Module for the definition of the pydantic schemas related to the Artifact model
"""

from pydantic import BaseModel, Field

from ei.cmpe.cmpe_api.schemas.artifact_archive import ArtifactArchiveBaseRead
from ei.cmpe.cmpe_api.schemas.attributes import AddedAt, PlanId


class ArtifactDirectoryPath(BaseModel):
    """
    Schema describing an Artifact, with only its attribute "directory_path" :
        - "directory_path" : local path to the directory of the artifact
    """

    directory_path: str | None = Field(description="local path to the directory of the artifact", default=None)


class ArtifactBaseRead(
    AddedAt,
):
    """
    Schema describing an Artifactory with attributes :
        - added_at : date of addition of the artifact
        - validated : validation state of the artifact
        - id : id of the artifact
    """

    id: int = Field(description="Id of the artifact")
    validated: bool = Field(description="Validation state of the artifact")
    version: str = Field(description="version of the artifact")


class ArtifactRead(ArtifactBaseRead, ArtifactDirectoryPath, PlanId):
    """
    Schema describing an Artifactory with attributes :
        - plan_id : id of the plan
        - added_at : date of addition of the artifact
        - directory_path : local path to the directory of the artifact
        - validated : validation state of the artifact
        - artifact_archives : list of artifact archives
    """

    artifact_archives: list[ArtifactArchiveBaseRead] = Field(description="List of artifact archives")


class ArtifactWrite(ArtifactDirectoryPath, PlanId):
    """
    Schema model describing an Artifactory, mainly used for creation with attributes :
        - plan_id : id of the plan
        - artifactory_url : url to the artifactory repository of the artifact
        - local_path : local path to the archive of the artifact
    """
