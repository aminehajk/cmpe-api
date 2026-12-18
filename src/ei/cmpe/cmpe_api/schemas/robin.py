from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field

from ei.cmpe.cmpe_api.schemas.base import BaseRead


class RobinBase(BaseModel):
    """
    Schema model describing a Robin application with attributes :
        - name : code / name of the Robin application
        - description : description of the Robin application
        - astro_team_name : code of the team to which belongs the robin code
    """

    model_config = ConfigDict(from_attributes=True, str_strip_whitespace=True)
    name: str = Field(
        description="Name / Code of the Robin application",
        min_length=4,
        max_length=4,
    )
    description: str = Field(description="Description of the Robin application", max_length=100)
    astro_team_name: str = Field(description="The team to which belongs the Robin code", min_length=4, max_length=4)


class RobinRead(RobinBase, BaseRead):
    """
    Schema model describing a Robin application, mainly for reading data, with attributes :
        - description : description of the Robin application
        - astro_team_name : code of the team to which belongs the robin code
        - added_at : date of addition
        - updated_at: date of last update
    """

    model_config = ConfigDict(from_attributes=True)
