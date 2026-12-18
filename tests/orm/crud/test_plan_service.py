"""
Test module of PlanServiceCRUD
"""


class TestPlanServiceCRUD:
    def test_add(self, session, faker, plan_in_db, service_in_db, plan_service_crud):
        plan_id = plan_in_db.id
        service_id = service_in_db.id
        count = faker.random_int()

        plan_service = plan_service_crud.add(plan_id=plan_id, service_id=service_id, count=count)
        assert plan_service in session
        assert plan_service.plan_id == plan_id
        assert plan_service.service_id == service_id
        assert plan_service.count == count

    def test_delete(self, plan_service_in_db, plan_service_crud):
        plan_id = plan_service_in_db.plan_id
        service_id = plan_service_in_db.service_id

        plan_service_crud.delete(plan_service_in_db)
        plan_service_crud.commit()
        plan_service = plan_service_crud.get(plan_id=plan_id, service_id=service_id)
        assert plan_service is None

    def test_fetch(self, plan_service_in_db, plan_service_crud):
        plan_services = plan_service_crud.fetch()
        assert plan_services
        assert len(plan_services) > 0
        assert plan_service_in_db in plan_services

    def test_fetch_empty(self, plan_service_crud):
        plan_services = plan_service_crud.fetch()
        assert not plan_services

    def test_fetch_plan_id(self, plan_service_in_db, plan_service_crud):
        plan_id = plan_service_in_db.plan_id
        plan_services = plan_service_crud.fetch(plan_id=plan_id)
        assert plan_services
        assert len(plan_services) > 0
        assert plan_service_in_db in plan_services

    def test_fetch_service_id(self, plan_service_in_db, plan_service_crud):
        service_id = plan_service_in_db.service_id
        plan_services = plan_service_crud.fetch(service_id=service_id)
        assert plan_services
        assert len(plan_services) > 0
        assert plan_service_in_db in plan_services

    def test_get(self, plan_service_in_db, plan_service_crud):
        plan_id = plan_service_in_db.plan_id
        service_id = plan_service_in_db.service_id

        plan_service = plan_service_crud.get(plan_id=plan_id, service_id=service_id)
        assert plan_service
        assert plan_service.plan_id == plan_id
        assert plan_service.service_id == service_id
