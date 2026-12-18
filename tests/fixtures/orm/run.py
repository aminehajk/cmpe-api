"""
Module for Run related test fixtures
"""

from pytest import fixture

from ei.cmpe.cmpe_api.orm.crud import RunCRUD
from ei.cmpe.cmpe_api.orm.models import Run


@fixture
def run(faker, artifact_archive, make_persoid) -> Run:
    yield Run(
        artifact_archive_id=artifact_archive.id,
        status=faker.word(),
        applicant=make_persoid(),
        last_run_date=faker.date_time(),
    )


@fixture
def run_crud(session) -> RunCRUD:
    yield RunCRUD(session)


@fixture
def run_in_db(faker, artifact_archive_in_db, make_persoid, run_crud) -> Run:
    run = run_crud.add(
        artifact_archive_id=artifact_archive_in_db.id,
        status=faker.word(),
        applicant=make_persoid(),
        last_run_date=faker.date_time(),
    )
    run_crud.commit()

    yield run

    run_crud.delete(run)
    run_crud.commit()
