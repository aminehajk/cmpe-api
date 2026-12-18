from pytest import fixture

from ei.cmpe.cmpe_api.lib.astro.user import AstroTeamUser, AstroUser


class TestAstroUser:
    @fixture
    def astro_user(self, faker, make_persoid) -> AstroUser:
        teams = [
            AstroTeamUser(
                code=faker.bothify("#?##"), manager=faker.boolean(), external=faker.boolean(), Official_team=True
            )
            for _ in range(5)
        ]
        yield AstroUser(persoid=make_persoid(), teams=teams)

    def test_get_team_names(self, astro_user):
        names = astro_user.get_team_names()
        assert names == [team.code for team in astro_user.teams]
