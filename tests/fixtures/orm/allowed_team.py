from typing import List

from pytest import fixture

from ei.cmpe.cmpe_api.orm.crud import AllowedTeamCRUD
from ei.cmpe.cmpe_api.orm.models import AllowedTeam


@fixture
def allowed_team_crud(session) -> AllowedTeamCRUD:
    yield AllowedTeamCRUD(session)


@fixture
def allowed_team(make_team_code) -> AllowedTeam:
    yield AllowedTeam(code=make_team_code())


@fixture
def allowed_team_in_db(session, allowed_team_crud, make_team_code) -> AllowedTeam:
    code = make_team_code()
    allowed_team = allowed_team_crud.get(code)
    if not allowed_team:
        allowed_team = allowed_team_crud.add(code)
        session.commit()

    yield allowed_team

    allowed_team_crud.delete(allowed_team)
    allowed_team_crud.commit()


@fixture
def allowed_teams_in_db(request, session, allowed_team_crud, make_allowed_team_code) -> List[AllowedTeam]:
    n = request.param

    allowed_teams = []
    for _ in range(n):
        code = make_allowed_team_code()

        allowed_team = allowed_team_crud.get(code)
        if not allowed_team:
            allowed_team = allowed_team_crud.add(code=code)
            allowed_teams.append(allowed_team)

    session.commit()

    yield allowed_teams

    for allowed_team in allowed_teams:
        allowed_team_crud.delete(allowed_team)
    session.commit()
