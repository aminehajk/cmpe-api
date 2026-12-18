from pydantic import BaseModel, Field

from ei.cmpe.cmpe_api.schemas.base import BaseRead


class TeamToServiceAstroTeamNameBase(BaseModel):
    """
    Schema model describing a TeamToService with only key attribute :
        - astro_team_name : name of the team
    """

    team_name: str = Field(alias="astro_team_name", description="Name of the team", min_length=4, max_length=4)


class TeamToServiceServiceIdBase(BaseModel):
    """
    Schema model describing a TeamToService with only key attribute :
        - service_id : id of the service
    """

    service_id: str = Field(description="id of the service")


class TeamToServiceRead(TeamToServiceAstroTeamNameBase, TeamToServiceServiceIdBase, BaseRead):
    """
    Schema model describing a TeamToService with attributes :
        - astro_team_name : name of the team
        - service_id : id of the service
        - added_at : date of addition
        - updated_at : date of last update
    """


class TeamToServiceTeamOnlyRead(TeamToServiceAstroTeamNameBase, BaseRead):
    """
    Schema model describing a TeamToService with attributes :
        - astro_team_name : name of the team
        - added_at : date of addition
        - updated_at : date of last update
    """
