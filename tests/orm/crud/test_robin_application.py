class TestRobinApplicationCRUD:
    def test_add(self, session, faker, robin_application_crud, astro_team):
        name = faker.bothify("####").upper()
        description = faker.sentence()

        robin_application = robin_application_crud.add(
            name=name, description=description, astro_team_name=astro_team.name
        )
        assert robin_application in session
        assert robin_application.name == name

    def test_delete(self, robin_application_in_db, robin_application_crud):
        robin_application_crud.delete(robin_application_in_db)
        robin_application_crud.commit()
        robin_application = robin_application_crud.get(robin_application_in_db.name)
        assert robin_application is None

    def test_fetch(self, robin_application_in_db, robin_application_crud):
        robin_applications = robin_application_crud.fetch()
        assert robin_applications
        assert len(robin_applications) > 0
        assert robin_application_in_db in robin_applications

    def test_fetch_empty(self, robin_application_crud):
        robin_applications = robin_application_crud.fetch()
        assert not robin_applications

    def test_fetch_astro_team_name(self, robin_application_in_db, robin_application_crud):
        robin_applications = robin_application_crud.fetch(astro_team_name=robin_application_in_db.astro_team_name)
        assert robin_applications
        assert len(robin_applications) > 0
        assert robin_application_in_db in robin_applications

    def test_fetch_astro_team_name_unknown(self, faker, robin_application_in_db, robin_application_crud):
        robin_applications = robin_application_crud.fetch(astro_team_name=faker.word())
        assert not robin_applications

    def test_get(self, robin_application_in_db, robin_application_crud):
        robin_application = robin_application_crud.get(robin_application_in_db.name)
        assert robin_application
        assert robin_application.name == robin_application_in_db.name

    def test_fetch_by_teams(self, robin_application_in_db, robin_application_crud):
        teams = [robin_application_in_db.astro_team_name]
        result = robin_application_crud.fetch_by_teams(teams)
        assert robin_application_in_db in result

    def test_fetch_by_teams_multiple_teams(self, faker, session, robin_application_crud):
        """fetch_by_teams returns robins belonging to any team in the list."""
        from ei.cmpe.cmpe_api.orm.crud import AstroTeamCRUD

        team_crud = AstroTeamCRUD(session)
        code_a = faker.bothify("#?##").upper()
        code_b = faker.bothify("#?##").upper()
        team_crud.add(code_a)
        team_crud.add(code_b)
        robin_a = robin_application_crud.add(
            name=faker.bothify("####").upper(), description=faker.sentence(), astro_team_name=code_a
        )
        robin_b = robin_application_crud.add(
            name=faker.bothify("####").upper(), description=faker.sentence(), astro_team_name=code_b
        )
        session.commit()

        result = robin_application_crud.fetch_by_teams([code_a, code_b])

        assert robin_a in result
        assert robin_b in result

    def test_fetch_by_teams_no_match(self, faker, robin_application_in_db, robin_application_crud):
        unknown_teams = [faker.bothify("#?##").upper(), faker.bothify("#?##").upper()]
        result = robin_application_crud.fetch_by_teams(unknown_teams)
        assert not result

    def test_fetch_by_teams_partial_match(self, faker, robin_application_in_db, robin_application_crud):
        """Only robins whose team is in the list are returned."""
        teams = [robin_application_in_db.astro_team_name, faker.bothify("#?##").upper()]
        result = robin_application_crud.fetch_by_teams(teams)
        assert robin_application_in_db in result
