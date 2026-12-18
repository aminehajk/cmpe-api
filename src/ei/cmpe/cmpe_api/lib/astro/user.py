from pydantic import BaseModel, Field


class AstroTeamCodeBase(BaseModel):
    code: str = Field(max_length=10, min_length=4, description="Origin code of the team")


class AstroTeamUser(AstroTeamCodeBase):
    manager: bool | None = Field(default=False, description="Indicate if the user is manager of the team")
    external: bool | None = Field(default=False, description="Indicate if the user if external to the company")
    official_team: bool | None = Field(
        default=False,
        description="indicate if the team officially defines the user’s primary role",  # noqa: RUF001
    )


class AstroUser(BaseModel):
    persoid: str = Field(description="The user name")
    teams: list[AstroTeamUser] = Field(description="The user teams")

    def get_team_names(self) -> list[str]:
        return [team.code for team in self.teams]

    def get_official_team(self) -> str:
        # Looking first for official team
        official = next((team.code for team in self.teams if team.official_team), None)
        if official:
            return official

        # If none, return first existing team
        # If none return empty string to avoid IndexError
        if self.teams:
            return self.teams[0].code

        return ""
