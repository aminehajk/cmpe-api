from ei.cmpe.cmpe_api.orm.models import AstroTeam


class TestAstroTeam:
    def test_init(self, faker):
        name = faker.bothify("?#??").upper()

        astro_team = AstroTeam(name=name)

        assert astro_team.name == name

    def test_repr(self, astro_team):
        astro_team_str = astro_team.__repr__()
        assert astro_team_str == (
            f"<AstroTeam(name={astro_team.name}, added_at={astro_team.added_at}, updated_at={astro_team.updated_at})>"
        )
