from pydantic import BaseModel, Field

from ei.cmpe.cmpe_api.schemas.base import BaseRead


class AllowedTeamBase(BaseModel):
    """
    Schema model describing an AllowedTeam with attributes :
        - code : name of the allowed team
    """

    code: str = Field(description="Code / name of the team", min_length=4, max_length=4)


class AllowedTeamRead(AllowedTeamBase, BaseRead):
    """
    Schema model describing an AllowedTeam, mainly used for reading data,
    with attributes :
        - code : code of the allowed team
        - added_at : date of creation of the allowed team
        - updated_at: date of last update of the allowed team
    """
