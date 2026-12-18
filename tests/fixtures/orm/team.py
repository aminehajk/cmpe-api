from typing import List

from pytest import fixture

from ei.cmpe.cmpe_api.orm.crud import AstroTeamCRUD
from ei.cmpe.cmpe_api.orm.models import AstroTeam


@fixture
def astro_team(make_team_code) -> AstroTeam:
    yield AstroTeam(name=make_team_code())


@fixture
def astro_team_crud(session) -> AstroTeamCRUD:
    yield AstroTeamCRUD(session)


@fixture
def astro_team_in_db(session, allowed_team_in_db, astro_team_crud) -> AstroTeam:
    astro_team_db = astro_team_crud.get(allowed_team_in_db.code)
    if not astro_team_db:
        astro_team_db = astro_team_crud.add(allowed_team_in_db.code)
        session.commit()

    yield astro_team_db

    astro_team_crud.delete(astro_team_db)
    session.commit()


@fixture
def astro_teams_in_db(request, make_team_code, session, astro_team_crud) -> List[AstroTeam]:
    n = request.param
    seen = set()
    astro_teams = []

    for _ in range(n):
        name = make_team_code()
        while name in seen or astro_team_crud.get(name):
            name = make_team_code()
        astro_team = astro_team_crud.get(name)
        seen.add(name)
        astro_team = astro_team_crud.add(name=name)
        astro_teams.append(astro_team)

    session.commit()

    yield astro_teams

    for astro_team in astro_teams:
        astro_team_crud.delete(astro_team)
    session.commit()
