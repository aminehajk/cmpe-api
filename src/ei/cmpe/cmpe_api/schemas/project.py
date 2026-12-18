"""
Module of definition of the pydantic schemas for the input and output related
to Project
"""

from pydantic import BaseModel, Field

from ei.cmpe.cmpe_api.orm.types import ProjectTypeEnum
from ei.cmpe.cmpe_api.schemas.attributes import ProjectType
from ei.cmpe.cmpe_api.schemas.base import BaseRead


class ProjectDeletedBase(BaseModel):
    """
    Schema model describing a Project, limited to its attribute :
        - deleted : deletion status of the project
    """

    deleted: bool = Field(description="Indicate if the project is deleted or not")


class ProjectIdBase(BaseModel):
    """
    Schema model describing a Project, limited to its attribute :
        - id : id of the project
    """

    id: int = Field(description="Id of the project")


class ProjectNameBase(BaseModel):
    """
    Schema model describing a Project, limited to its attribute :
        - name : name of the project
    """

    name: str = Field(description="Name of the project", max_length=50)


class ProjectBase(ProjectType):
    """
    Schema model describing a Project with attributes :
        - suffix
        - description
        - administration_group
        - distribution_list
        - ad_organizational_unit
        - ci_service_account
        - responsible_team_name
        - responsible_robin_name
        - type
    """

    suffix: str = Field(description="Suffix added to the project's name", max_length=50)
    description: str = Field(description="Description of the project", max_length=100)
    administration_group: str = Field(description="Administration group", max_length=50)
    distribution_list: str = Field(description="Distribution list", max_length=100)
    ad_organizational_unit: str = Field(description="AD organizational unit", max_length=100)
    ci_service_account: str = Field(description="CI service account", max_length=25)
    responsible_team_name: str = Field(description="The responsible team of the project", min_length=4, max_length=4)
    responsible_robin_name: str = Field(
        description="The responsible robin code of the project", min_length=4, max_length=4
    )
    type: ProjectTypeEnum = Field(description="Unique value representing the project type")


class ProjectRead(BaseRead, ProjectBase, ProjectDeletedBase, ProjectNameBase, ProjectIdBase):
    """
    Schema model describing a Project, mainly used for data reading,
    with attributes :
        - id : id of the project
        - name : name of the project
        - suffix
        - description
        - administration_group
        - distribution_list
        - ad_organizational_unit
        - ci_service_account
        - created_by
        - last_updated_by
        - deleted
        - responsible_team_name
        - responsible_robin_name
        - project_type_name
        - added_at : date of addition
        - updated_at: date of last update
    """

    created_by: str = Field(description="Creator of the project", max_length=50)
    last_updated_by: str = Field(description="Last updater of the project", max_length=50)


class UserProjectRead(BaseRead, ProjectIdBase, ProjectNameBase, ProjectBase):
    """
    Schema model describing a Project, mainly used for user data reading,
    with attributes :
        - id : id of the project
        - name : name of the project
        - suffix
        - description
        - administration_group
        - distribution_list
        - ad_organizational_unit
        - ci_service_account
        - deleted
        - responsible_team_name
        - responsible_robin_name
        - project_type_name
    """
