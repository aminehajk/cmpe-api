class TestTeamToServiceCRUD:
    def test_add(self, session, faker, team_to_service_crud, astro_team, service):
        team_to_service = team_to_service_crud.add(astro_team_name=astro_team.name, service_id=service.id)
        assert team_to_service in session
        assert team_to_service.astro_team_name == astro_team.name
        assert team_to_service.service_id == service.id

    def test_delete(self, team_to_service_in_db, team_to_service_crud):
        team_to_service_crud.delete(team_to_service_in_db)
        team_to_service_crud.commit()
        team_to_service = team_to_service_crud.get(
            astro_team_name=team_to_service_in_db.astro_team_name, service_id=team_to_service_in_db.service_id
        )
        assert team_to_service is None

    def test_fetch(self, team_to_service_in_db, team_to_service_crud):
        team_to_services = team_to_service_crud.fetch()
        assert team_to_services
        assert team_to_service_in_db in team_to_services

    def test_get(self, team_to_service_in_db, team_to_service_crud):
        team_to_service = team_to_service_crud.get(
            astro_team_name=team_to_service_in_db.astro_team_name, service_id=team_to_service_in_db.service_id
        )
        assert team_to_service
        assert team_to_service.astro_team_name == team_to_service_in_db.astro_team_name
        assert team_to_service.service_id == team_to_service.service_id
