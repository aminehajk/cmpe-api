"""
Definition of the pydantic schema related to Service
"""

from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from ei.cmpe.cmpe_api.schemas.attributes import (
    Platform,
    ServiceCategory,
    ServiceName,
    ServicePipeline,
    ServiceStage,
    Tool,
)
from ei.cmpe.cmpe_api.schemas.base import BaseRead


class ServiceIdBase(BaseModel):
    """
    Schema model describing a Service with only attributes :
        - id : id of the service
    """

    id: int = Field(description="Unique id corresponding to one service")


class ServiceInputFormBase(BaseModel):
    """
    Schema model describing a Service with only attribute :
        - input_form : JSON inputs needed to deploy the service
    """

    input_form: list[dict[str, Any]] | None = Field(
        description="JSON inputs needed to deploy the service", default=None
    )


class ServiceArtifactoryUrlBase(BaseModel):
    """
    Schema model describing a Service with only attributes :
        - artifactory_url : url to the repository containing the service
    """

    artifactory_url: str = Field(description="Url of the repository of the service", max_length=200)


class ServiceVersionBase(BaseModel):
    """
    Schema model describing only the attribute "version" a service :
        - version : the version of the service
    """

    version: str = Field(description="Version of the service", max_length=6)


class ServiceBase(ServiceCategory, ServiceName, Platform, Tool):
    """
    Schema model describing a Service with attributes :
        - name : name of the service
        - version : version of the service deployed
        - owner_team_name : the team to which belongs the service
        - platform: the platform of the service
        - tool : the tool of the service
        - category : the category of service
    """

    owner_team_name: str = Field(description="The team to which belongs the service")


class ServiceWrite(
    ServiceArtifactoryUrlBase, ServiceInputFormBase, ServiceVersionBase, ServiceBase, ServicePipeline, ServiceStage
):
    """
    Schema model describing a Service with attributes :
        - name : name of the service
        - artifactory_url : url to the repository containing the template of the form
        - version : version of the service deployed
        - input_form : JSON inputs needed to deploy the service
        - owner_team_name : the team to which belongs the service
        - platform: the platform of the service
        - tool : the tool of the service
        - category : the category of service
        - pipeline : the repo pipeline of service
        - stage : the stage of service
    """


class ServiceRead(
    ServiceIdBase, ServiceBase, ServiceArtifactoryUrlBase, BaseRead, ServiceVersionBase, ServicePipeline, ServiceStage
):
    """
    Schema model describing a Service, mainly used for reading data,
    with attributes :
        - id : id of the service
        - name : name of the service
        - artifactory_url : url to the repository containing the template of the form
        - version : version of the service deployed
        - input_form : JSON inputs needed to deploy the service
        - owner_team_name : the team to which belongs the service
        - service_category : the category of service
        - pipeline : the repo pipeline of service
        - stage : the stage of service
        - platform: the platform category of a service
        - added_at : date of addition
        - updated_at: date of last update
    """


class UserServiceRead(ServiceIdBase, ServiceBase, BaseRead, ServiceVersionBase, ServicePipeline, ServiceStage):
    """
    Schema model describing a Service, mainly used for user reading data,
    with attributes :
        - id : id of the service
        - name : name of the service
        - version : version of the service deployed
        - owner_team_name : the team to which belongs the service
        - service_category : the category of service
        - platform: the platform category of a service
        - pipeline : the repo pipeline of service
        - stage : the stage of service
    """


class VariableLabel(BaseModel):
    """
    Schema model describing only the attribute label of a terraform variable
        label: label d'une variable terraform
    """

    label: str = Field(description="Variable name")


class ServiceVariable(BaseModel):
    """
    Schema model describing a artifact form with attributes :
        - name : variable full name
        - type : variable base type (string, number, bool, list, object)
        - typedetail : inner detail for compound types (list / object), None for scalar types
        - description : variable description
        - default : default value
        - required : is the variable required or not
    """

    name: str = Field(description="Variable full name")
    type: str = Field(description="Variable base type (string, number, bool, list, object)")
    typedetail: str | None = Field(description="inner detail for compound types (list / object)", default=None)
    description: str | None = Field(description="Variable description", default=None)
    default: Any | None = Field(description="Variable default", default=None)
    required: bool | None = Field(description="Is the variable required or not", default=False)

    model_config = ConfigDict(extra="ignore")


class ArtifactVariable(VariableLabel):
    """
    Schema model describing a artifact form with attributes :
        - name : variable full name
        - label: variable label
        - type : variable type
        - description : variable description
        - default : default value
        - required : is the variable required or not
        - validation : variable validation criteria
        - error_message : Variable message in case of error
    """

    service_variable: ServiceVariable
    validation: list[dict[str, str]] | None = Field(description="Variable validation criteria", default=None)
    error_message: str | None = Field(description="Variable message in case of error", default=None)

    model_config = ConfigDict(extra="ignore")


class ArtifactForm(BaseModel):
    """
    Schema model describing a artifact form with attributes :
        - service_id
        - iteration
        - variables
    """

    service_id: int = Field(description="Id of the service")
    iteration: int = Field(description="Iteration of the service")
    variables: list[ArtifactVariable]

    model_config = ConfigDict(extra="ignore")
