from typing import TYPE_CHECKING

from pydantic import BaseModel, ConfigDict, Field

if TYPE_CHECKING:
    from ei.cmpe.cmpe_api.schemas.robin import RobinRead

from ei.cmpe.cmpe_api.security.level import SecurityLevel


class User(BaseModel):
    persoid: str = Field(description="User identifier")
    teams: list[str] = Field(default_factory=list, description="User teams (all Astro teams)")
    effective_teams: list[str] = Field(
        default_factory=list,
        description="User teams that are allowed on this platform (user.teams ∩ allowed_teams)",
    )
    level: SecurityLevel = Field(description="User security level")
    official_team: str = Field(description="User official team")


class UserContext(BaseModel):
    """User Context
    - official team
    - robins
    """

    model_config = ConfigDict(from_attributes=True)

    robins: list["RobinRead"] = Field(default_factory=list, description="The user robins")
    official_team: str = Field(description="The user official team")
