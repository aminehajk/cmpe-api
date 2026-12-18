"""
Test module of BaseBasePlanHandler
"""

from fastapi import HTTPException
from pytest import raises

from ei.cmpe.cmpe_api.handlers import ProjectHandler, ServiceHandler
from ei.cmpe.cmpe_api.handlers.plan import BasePlanHandler
from ei.cmpe.cmpe_api.orm.crud import PlanCRUD
from ei.cmpe.cmpe_api.schemas import PlanServiceWrite, PlanWrite


class TestBasePlanHandler:
    def test_init(self, session, project_handler, service_handler):
        plan_handler = BasePlanHandler(
            session=session, project_handler=project_handler, service_handler=service_handler
        )
        assert plan_handler
        assert isinstance(plan_handler.crud, PlanCRUD)
        assert isinstance(plan_handler.project_handler, ProjectHandler)
        assert isinstance(plan_handler.service_handler, ServiceHandler)

    def test_create_from_project(self, faker, project_in_db, service_in_db, base_plan_handler):
        project_id = project_in_db.id
        service_id = service_in_db.id
        count = faker.random_int()

        schema = PlanServiceWrite(id=service_id, count=count)

        plan = base_plan_handler.create_from_project(project_id=project_id, payload=[schema])
        assert plan.id is not None
        assert plan.project_id == project_id
        assert len(plan.services) == 1

    def test_create_from_project_project_not_found(self, faker, service_in_db, base_plan_handler):
        project_id = faker.random_int()
        service_id = service_in_db.id
        count = faker.random_int()

        schema = PlanServiceWrite(id=service_id, count=count)

        with raises(HTTPException):
            _ = base_plan_handler.create_from_project(project_id=project_id, payload=[schema])

    def test_create_from_project_service_not_found(self, faker, project_in_db, base_plan_handler):
        project_id = project_in_db.id
        service_id = faker.random_int()
        count = faker.random_int()

        schema = PlanServiceWrite(id=service_id, count=count)

        with raises(HTTPException):
            _ = base_plan_handler.create_from_project(project_id=project_id, payload=[schema])

    def test_create_in_db(self, faker, project_in_db, base_plan_handler):
        project_id = project_in_db.id

        plan = base_plan_handler.create_in_db(PlanWrite(project_id=project_id))

        assert plan.project_id == project_id
        assert plan.added_at is not None
        assert plan.updated_at is not None

    def test_delete_in_db(self, plan_in_db, plan_crud, base_plan_handler):
        plan_id = plan_in_db.id
        base_plan_handler.delete_in_db(plan_id=plan_id)
        assert not plan_crud.get(plan_id=plan_id)

    def test_delete_in_db_not_found(self, faker, base_plan_handler):
        with raises(HTTPException):
            base_plan_handler.delete_in_db(plan_id=faker.random_int())

    def test_fetch_in_db(self, plan_in_db, base_plan_handler):
        plans = base_plan_handler.fetch_in_db()
        assert plans
        assert len(plans) > 0
        assert plan_in_db in plans

    def test_fetch_in_db_empty(self, base_plan_handler):
        plans = base_plan_handler.fetch_in_db()
        assert not plans

    def test_get_in_db(self, plan_in_db, base_plan_handler):
        plan_id = plan_in_db.id
        project_id = plan_in_db.project_id

        plan = base_plan_handler.get_in_db(plan_id=plan_id)
        assert plan.id == plan_id
        assert plan.project_id == project_id

    def test_get_in_db_not_found(self, faker, base_plan_handler):
        plan_id = faker.random_int()
        with raises(HTTPException):
            base_plan_handler.get_in_db(plan_id=plan_id)
