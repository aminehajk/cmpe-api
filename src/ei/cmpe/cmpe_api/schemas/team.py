"""
Module for the definition of Pydantic schemas related to the AstroTeam model
"""

from pydantic import BaseModel, Field

from ei.cmpe.cmpe_api.schemas.base import BaseRead


class AstroTeamBase(BaseModel):
    """
    Schema model describing an Astro team with attributes :
        - name : name of the team
    """

    name: str = Field(description="Name of the team", min_length=4, max_length=4)


class AstroTeamRead(BaseRead, AstroTeamBase):
    """
    Schema model describing an Astro team, mainly used for reading data,
    with attributes :
        - name : name of the team
        - added_at: date of addition of the team
        - updated_at: date of last update of the team
    """
