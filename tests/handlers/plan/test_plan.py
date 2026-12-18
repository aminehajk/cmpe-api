"""
Test module of PlanHandler
"""

from fastapi import HTTPException
from pytest import raises

from ei.cmpe.cmpe_api.schemas import PlanServiceWrite


class TestPlanHandler:
    def test_create_by_user(self, faker, project_in_db, service_in_db, user, plan_handler):
        project_id = project_in_db.id
        service_id = service_in_db.id
        count = faker.random_int()

        schema = PlanServiceWrite(id=service_id, count=count)

        plan = plan_handler.create_by_user(project_id=project_id, payload=[schema], user=user)
        assert plan.id is not None
        assert plan.project_id == project_id
        assert len(plan.services) == 1

    def test_create_by_user_forbidden(self, faker, project_in_db, service_in_db, user, plan_handler):
        user.teams = [faker.bothify("#?##"), faker.bothify("#?##")]

        project_id = project_in_db.id
        service_id = service_in_db.id
        count = faker.random_int()

        schema = PlanServiceWrite(id=service_id, count=count)

        with raises(HTTPException):
            _ = plan_handler.create_by_user(project_id=project_id, payload=[schema], user=user)

    def test_create_by_user_not_found(self, faker, user, service_in_db, plan_handler):
        service_id = service_in_db.id
        project_id = faker.random_int()
        count = faker.random_int()

        schema = PlanServiceWrite(id=service_id, count=count)

        with raises(HTTPException):
            _ = plan_handler.create_by_user(project_id=project_id, payload=[schema], user=user)

    def test_delete_by_user(self, faker, plan_in_db, user, plan_crud, plan_handler):
        plan_id = plan_in_db.id

        plan_handler.delete_by_user(plan_id=plan_id, user=user)
        assert plan_crud.get(plan_id=plan_in_db.id) is None

    def test_delete_by_user_forbidden(self, faker, plan_in_db, user, plan_handler):
        user.teams = [faker.bothify("#?##"), faker.bothify("#?##")]
        plan_id = plan_in_db.id

        with raises(HTTPException):
            plan_handler.delete_by_user(plan_id=plan_id, user=user)

    def test_delete_by_user_not_found(self, faker, user, plan_handler):
        plan_id = faker.random_int()

        with raises(HTTPException):
            plan_handler.delete_by_user(plan_id=plan_id, user=user)

    def test_get_by_user(self, faker, plan_in_db, plan_service_in_db, user, plan_handler):
        plan_id = plan_in_db.id

        plan = plan_handler.get_by_user(plan_id=plan_id, user=user)
        assert plan.id is not None
        assert len(plan.services) == 1

    def test_get_by_user_forbidden(self, faker, plan_in_db, user, plan_handler):
        user.teams = [faker.bothify("#?##"), faker.bothify("#?##")]

        plan_id = plan_in_db.id

        with raises(HTTPException):
            _ = plan_handler.get_by_user(plan_id=plan_id, user=user)

    def test_get_by_user_not_found(self, faker, user, plan_handler):
        plan_id = faker.random_int()

        with raises(HTTPException):
            _ = plan_handler.get_by_user(plan_id=plan_id, user=user)
