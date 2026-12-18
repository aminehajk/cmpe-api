from ei.cmpe.cmpe_api.orm.models import RobinApplication


class TestRobinApplication:
    def test_init(self, faker, astro_team):
        name = faker.bothify("####").upper()
        description = faker.sentence()

        robin_application = RobinApplication(name=name, description=description, astro_team_name=astro_team.name)

        assert robin_application.name == name
        assert robin_application.description == description
        assert robin_application.astro_team_name == astro_team.name

    def test_repr(self, robin_application):
        robin_application_str = robin_application.__repr__()
        assert robin_application_str == (
            "<RobinApplication("
            f"name={robin_application.name}, "
            f"description={robin_application.description}, "
            f"astro_team_name={robin_application.astro_team_name}, "
            f"added_at={robin_application.added_at}, "
            f"updated_at={robin_application.updated_at}"
            ")>"
        )
