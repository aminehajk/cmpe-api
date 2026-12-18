from pytest import fixture

from ei.cmpe.cmpe_api.orm.crud import TeamToServiceCRUD
from ei.cmpe.cmpe_api.orm.models import TeamToService


@fixture
def team_to_service(faker, astro_team, service):
    yield TeamToService(astro_team_name=astro_team.name, service_id=service.id)


@fixture
def team_to_service_crud(session) -> TeamToServiceCRUD:
    yield TeamToServiceCRUD(session)


@fixture
def team_to_service_in_db(session, astro_team_in_db, service_in_db, team_to_service_crud) -> TeamToService:
    team_to_service = team_to_service_crud.get(astro_team_in_db.name, service_in_db.id)
    if not team_to_service:
        team_to_service = team_to_service_crud.add(astro_team_name=astro_team_in_db.name, service_id=service_in_db.id)
        session.commit()

    yield team_to_service

    team_to_service_crud.delete(team_to_service)
    session.commit()
