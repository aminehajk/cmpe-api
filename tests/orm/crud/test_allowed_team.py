class TestAllowedTeamCRUD:
    def test_add(self, session, allowed_team_crud, make_team_code):
        code = make_team_code()

        allowed_team = allowed_team_crud.add(code)
        assert allowed_team in session
        assert allowed_team.code == code

    def test_delete(self, allowed_team_in_db, allowed_team_crud):
        allowed_team_crud.delete(allowed_team_in_db)
        allowed_team_crud.commit()
        allowed_team = allowed_team_crud.get(allowed_team_in_db.code)
        assert allowed_team is None

    def test_fetch(self, allowed_team_in_db, allowed_team_crud):
        allowed_teams = allowed_team_crud.fetch()
        assert allowed_teams
        assert len(allowed_teams) > 0
        assert allowed_team_in_db in allowed_teams

    def test_get(self, allowed_team_in_db, allowed_team_crud):
        allowed_team = allowed_team_crud.get(allowed_team_in_db.code)
        assert allowed_team
        assert allowed_team.code == allowed_team_in_db.code
