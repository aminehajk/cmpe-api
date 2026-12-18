class TestTeamCRUD:
    def test_add(self, session, faker, astro_team_crud):
        name = faker.word()

        astro_team = astro_team_crud.add(name=name)
        assert astro_team in session
        assert astro_team.name == name
        session.flush()
        assert astro_team.added_at is not None
        assert astro_team.updated_at is not None

    def test_delete(self, astro_team_in_db, astro_team_crud):
        astro_team_crud.delete(astro_team_in_db)
        astro_team_crud.commit()
        astro_team = astro_team_crud.get(astro_team_in_db.name)
        assert astro_team is None

    def test_fetch(self, astro_team_in_db, astro_team_crud):
        astro_teams = astro_team_crud.fetch()
        assert astro_teams
        assert astro_team_in_db in astro_teams

    def test_get(self, astro_team_in_db, astro_team_crud):
        astro_team = astro_team_crud.get(astro_team_in_db.name)
        assert astro_team
        assert astro_team.name == astro_team_in_db.name

    def test_fetch_by_teams(self, astro_team_in_db, astro_team_crud):
        teams = astro_team_crud.fetch_by_teams([astro_team_in_db.name])
        assert astro_team_in_db in teams

    def test_fetch_by_teams_no_match(self, make_team_code, astro_team_crud):
        teams = astro_team_crud.fetch_by_teams([make_team_code(), make_team_code()])
        assert list(teams) == []

    def test_fetch_by_teams_partial_match(self, session, astro_team_in_db, astro_team_crud, make_team_code):
        other = astro_team_crud.add(make_team_code())
        session.commit()
        unknown = make_team_code()

        teams = astro_team_crud.fetch_by_teams([astro_team_in_db.name, other.name, unknown])

        names = [t.name for t in teams]
        assert astro_team_in_db.name in names
        assert other.name in names
        assert unknown not in names

    def test_fetch_by_teams_empty_list_returns_nothing(self, astro_team_in_db, astro_team_crud):
        teams = astro_team_crud.fetch_by_teams([])
        assert list(teams) == []
