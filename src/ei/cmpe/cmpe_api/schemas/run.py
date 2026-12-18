"""
Pydantic schema used for Run input or output
"""

from datetime import datetime

from pydantic import BaseModel, Field

from ei.cmpe.cmpe_api.orm.types import RegionStageEnum, RunTypeEnum
from ei.cmpe.cmpe_api.schemas.attributes import ArtifactArchiveId
from ei.cmpe.cmpe_api.schemas.base import BaseRead


class RunIdBase(BaseModel):
    """
    Schema model describing a Run with its attribute "id" :
        - id : Id of the run
    """

    id: int = Field(description="Unique id referencing a run")


class RunWrite(ArtifactArchiveId):
    """
    Schema model describing a Run with its attribute :
        - plan_id : Id of the plan
        - status : status of the run
        - applicant : applicant of the run
        - input_request : user input request used in the run
    """

    applicant: str = Field(description="Persoid of the applicant")
    status: str | None = Field(description="status of the run", default=None)
    workspace_id: str | None = Field(description="Terraform workspace id", default=None)
    workspace_name: str | None = Field(description="Terraform workspace name", default=None)
    terraform_run_id: str | None = Field(description="Terraform run id", default=None)
    stage: RegionStageEnum | None = Field(description="Deployment stage", default=None)
    run_type: RunTypeEnum | None = Field(description="Type of the run (APPLY or DESTROY)", default=None)


class RunRead(BaseRead, RunWrite, RunIdBase):
    """
    Schema model describing a Run, mainly used for reading data, with its attribute :
        - id : id of the run
        - artifact_id: id of the artifact
        - applicant : applicant of the run
        - status : status of the run
        - last_run_date : date of last execution of the run
        - added_at : date of creation of the run
        - updated_at : date of last update of the run
    """

    last_run_date: datetime = Field(description="Date of the last execution of the run")
