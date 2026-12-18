from pytest import fixture

from ei.cmpe.cmpe_api.orm.crud import RobinApplicationCRUD
from ei.cmpe.cmpe_api.orm.models import RobinApplication


@fixture
def robin_application(faker, astro_team) -> RobinApplication:
    yield RobinApplication(
        name=faker.bothify("####").upper(), description=faker.sentence(), astro_team_name=astro_team.name
    )


@fixture
def robin_application_crud(session) -> RobinApplicationCRUD:
    yield RobinApplicationCRUD(session)


@fixture
def robin_application_in_db(faker, session, astro_team_in_db, robin_application_crud) -> RobinApplication:
    name = faker.bothify("####").upper()

    robin_application_db = robin_application_crud.get(name)
    if not robin_application_db:
        robin_application_db = robin_application_crud.add(
            name=faker.bothify("####").upper(), description=faker.sentence(), astro_team_name=astro_team_in_db.name
        )
        session.commit()

    yield robin_application_db

    robin_application_crud.delete(robin_application_db)
    session.commit()
