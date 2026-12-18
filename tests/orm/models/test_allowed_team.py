from ei.cmpe.cmpe_api.orm.models import AllowedTeam


class TestAllowedTeam:
    def test_init(self, faker):
        code = faker.bothify("#?##")

        allowed_team = AllowedTeam(code=code)

        assert allowed_team.code == code

    def test_repr(self, allowed_team):
        allowed_team_str = allowed_team.__repr__()
        assert allowed_team_str == (
            f"<AllowedTeam("
            f"code={allowed_team.code}, "
            f"added_at={allowed_team.added_at}, "
            f"updated_at={allowed_team.updated_at}"
            ")>"
        )
