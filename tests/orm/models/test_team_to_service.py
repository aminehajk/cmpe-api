from ei.cmpe.cmpe_api.orm.models import TeamToService


class TestTeamToService:
    def test_init(self, faker, astro_team, service):
        team_to_service = TeamToService(astro_team_name=astro_team.name, service_id=service.id)

        assert team_to_service.astro_team_name == astro_team.name
        assert team_to_service.service_id == service.id

    def test_repr(self, team_to_service):
        team_to_service_str = team_to_service.__repr__()
        assert team_to_service_str == (
            "<TeamToService("
            f"astro_team_name={team_to_service.astro_team_name}, "
            f"service_id={team_to_service.service_id}, "
            f"added_at={team_to_service.added_at}, "
            f"updated_at={team_to_service.updated_at}"
            ")>"
        )
