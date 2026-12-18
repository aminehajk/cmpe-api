"""
Module of definition of the Pydantic schemas, with only one or few specific
attributes to subclass
"""

from datetime import datetime

from pydantic import BaseModel, Field

from ei.cmpe.cmpe_api.orm.types import CategoryEnum, PlatformEnum, ProjectTypeEnum, RegionStageEnum, StageEnum, ToolEnum


class AddedAt(BaseModel):
    """
    Schema model describing an attribute "added_at" :
        - added_at : date of addition
    """

    added_at: datetime = Field(description="Date of addition")


class ArtifactId(BaseModel):
    """
    Schema model describing an attribute "artifact_id" :
        - artifact_id : Id of an artifact
    """

    artifact_id: int = Field(description="Unique id referencing an artifact")


class ArtifactArchiveId(BaseModel):
    """
    Schema model describing an attribute "artifact_archive_id" :
        - artifact_archive_id : Id of an artifact archive
    """

    artifact_archive_id: int = Field(description="Unique id referencing an artifact archive")


class BatchId(BaseModel):
    """
    Schema model describing an attribute "batch_id" :
        - batch_id : Id of a batch
    """

    batch_id: int = Field(description="Unique id referencing a batch")


class DeploymentId(BaseModel):
    """
    Schema model describing an attribute "project_deployment_id" :
        - deployment_id : Id of a project deployment
    """

    deployment_id: int = Field(description="Unique id referencing a deployment")


class PlanId(BaseModel):
    """
    Schema model describing an attribute "plan_id" :
        - plan_id : Id of a plan
    """

    plan_id: int = Field(description="Unique id referencing a plan")


class Platform(BaseModel):
    """
    Schema model describing an attribute "platform" :
        - platform : Platform
    """

    platform: PlatformEnum = Field(description="Platform")


class ProjectId(BaseModel):
    """
    Schema model describing an attribute "project_id" :
        - project_id : id of a project
    """

    project_id: int = Field(description="Unique id referencing a project")


class ResultId(BaseModel):
    """
    Schema model describing an attribute "result_id" :
        - result_id : Id of a result
    """

    result_id: int = Field(description="Unique id referencing a result")


class RunId(BaseModel):
    """
    Schema model describing an attribute "run_id" :
        - run_id : Id of a run
    """

    run_id: int = Field(description="Unique id referencing a run")


class ServiceId(BaseModel):
    """
    Schema model describing an attribute "service_id" :
        - service_id : Id of a service
    """

    service_id: int = Field(description="Unique id referencing a service")


class ProjectType(BaseModel):
    """
    Schema model describing an attribute "project_type" :
        - project_type : type of the project
    """

    type: ProjectTypeEnum = Field(description="Type of a project")


class ServiceCategory(BaseModel):
    """
    Schema model describing an attribute "service_category" :
        - category : category of a service
    """

    category: CategoryEnum = Field(description="Category of a service")


class ServiceStage(BaseModel):
    """
    Schema model describing an attribute "stage" :
        - stage : stage of a service
    """

    stage: StageEnum = Field(description="Stage of a service")


class ServicePipeline(BaseModel):
    """
    Schema model describing an attribute "pipeline" :
        - pipeline : repo pipeline of the service
    """

    pipeline: str = Field(description="The repo pipeline of the service")


class ServiceName(BaseModel):
    """
    Schema model describing an attribute "service_name" :
        - name : name of the service
    """

    name: str = Field(description="Name of the service")  # TODO Add pattern constraint


class Stage(BaseModel):
    """
    Schema model describing an attribute "stage" :
        - stage : stage
    """

    stage: RegionStageEnum = Field(description="Stage")


class Tool(BaseModel):
    """
    Schema model describing an attribute "tool" :
        - tool : tool
    """

    tool: ToolEnum = Field(description="Tool")


class UpdatedAt(BaseModel):
    """
    Schema model describing an attribute "updated_at" :
        - added_at : date of addition
    """

    updated_at: datetime = Field(description="Date of last update")
