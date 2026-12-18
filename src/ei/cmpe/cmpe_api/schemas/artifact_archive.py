"""
Module for the definition of the pydantic schemas related to the ArtifactArchive model
"""

from pydantic import BaseModel, Field

from ei.cmpe.cmpe_api.schemas.attributes import AddedAt, ArtifactId, Stage, UpdatedAt


class ArtifactUrl(BaseModel):
    """
    Schema describing an ArtifactArchive, with only its attribute "artifactory_url" :
        - "artifactory_url" : url to the artifactory repository of the artifact_archive
    """

    artifactory_url: str | None = Field(description="Url to the artifactory repository of the artifact", default=None)


class ArtifactInputRequest(BaseModel):
    """
    Schema describing an ArtifactArchive, with only its attribute "input_request" :
        - "input_request" : stage variables
    """

    input_request: dict | None = Field(description="stage variables", default=None)


class ArtifactArchiveBaseRead(AddedAt, Stage):
    """
    Schema describing an Artifactory with attributes :
        - id : id of the artifact archive
        - artifactory_url : url to the artifactory repository of the artifact_archive
        - added_at : date of addition of the artifact archive
        - stage : artifact archive stage
    """

    id: int = Field(description="Id of the artifact archive")


class ArtifactArchiveRead(UpdatedAt, ArtifactId, ArtifactUrl, ArtifactInputRequest, ArtifactArchiveBaseRead):
    """
    Schema describing an Artifactory with attributes :
        - id : id of the artifact archive
        - artifact_id : id of the artifact
        - artifactory_url : url to the artifactory repository of the artifact_archive
        - added_at : date of addition of the artifact archive
        - updated_at : date of update of the artifact archive
        - input_request : stage variables
        - stage : artifact archive stage
    """


class ArtifactArchiveWrite(ArtifactUrl, ArtifactInputRequest, Stage, ArtifactId):
    """
    Schema model describing an Artifactory, mainly used for creation with attributes :
        - artifact_id : id of the artifact
        - artifactory_url : url to the artifactory repository of the artifact
        - input_request : stage variables
        - stage : artifact archive stage
    """
