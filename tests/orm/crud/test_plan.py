"""
Test module of PlanCRUD
"""


class TestPlanCRUD:
    def test_add(self, session, faker, project_in_db, plan_crud):
        project_id = project_in_db.id

        plan = plan_crud.add(project_id=project_id)
        assert plan in session
        assert plan.project_id == project_id

    def test_delete(self, plan_in_db, plan_crud):
        plan_crud.delete(plan_in_db)
        plan_crud.commit()
        plan = plan_crud.get(plan_id=plan_in_db.id)
        assert plan is None

    def test_fetch(self, plan_in_db, plan_crud):
        plans = plan_crud.fetch()
        assert plans
        assert len(plans) > 0
        assert plan_in_db in plans

    def test_fetch_empty(self, plan_crud):
        plans = plan_crud.fetch()
        assert not plans

    def test_get(self, plan_in_db, plan_crud):
        plan_id = plan_in_db.id
        project_id = plan_in_db.project_id

        plan = plan_crud.get(plan_id=plan_id)
        assert plan
        assert plan.project_id == project_id
