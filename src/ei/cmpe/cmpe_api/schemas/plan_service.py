"""
Module for the definition of the pydantic schemas related to
the PlanService model
"""

from pydantic import BaseModel, Field

from ei.cmpe.cmpe_api.schemas.attributes import ServiceId
from ei.cmpe.cmpe_api.schemas.service import ServiceRead


class PlanServiceBase(ServiceId):
    """
    Schema model description a PlanService with attributes :
        - service_id : id of the service
        - plan_id : id of the plan
        - name : name of the service
        - count : count of the wanted service to plan in the plan
    """

    count: int = Field(description="The number of service", default=1)


class PlanServiceRead(BaseModel):
    service: ServiceRead = Field(description="Service requested")
    count: int = Field(description="The number of service", default=1)


class PlanServiceWrite(BaseModel):
    """
    Schema model describing a PlanService with attributes :
        - id : id of the service to add to a plan
        - count : count of the wanted service to plan in the plan
    """

    id: int = Field(description="Id referencing a service")
    count: int = Field(description="The number of service the user asked for", default=1)
