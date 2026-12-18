"""
Module for the definition of the pydantic schemas related to the Plan model
"""

from typing import Any

from pydantic import BaseModel, Field

from ei.cmpe.cmpe_api.schemas.attributes import ProjectId
from ei.cmpe.cmpe_api.schemas.base import BaseRead
from ei.cmpe.cmpe_api.schemas.plan_service import PlanServiceBase, PlanServiceRead


class PlanIdBase(BaseModel):
    """
    Schema model describing a Plan, with only its attribute "id"
    """

    id: int = Field(description="Id referencing a plan")


class PlanReadBase(PlanIdBase, BaseRead, ProjectId):
    """
    Schema describing a Plan, read for a Project, with attributes :
        - id : plan id
        - project_id : id of the project
        - updated_at: date of last update
        - added_at: date of addition
        - services: a list of services
    """

    services: list[PlanServiceBase] = Field(description="Plan services")


class PlanRead(PlanIdBase, BaseRead, ProjectId):
    """
    Schema describing a Plan, read for a Project, with attributes :
        - id : plan id
        - project_id : id of the project
        - updated_at: date of last update
        - added_at: date of addition
        - services: a list of services
    """

    services: list[PlanServiceRead] = Field(description="Plan services")


class PlanWrite(ProjectId):
    """
    Schema model describing a plan, mainly used for creation
    """


class PlanForm(BaseModel):
    """
    Service model with user service form request
    """

    service_reference: str = Field(description="The reference of the service built on its name")
    service_id: int = Field(description="Unique id corresponding to the service")
    input: dict[str, Any] = Field(description="The service input request form generated for the user")
