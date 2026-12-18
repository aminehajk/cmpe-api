"""
Test module of PlanService model
"""

from ei.cmpe.cmpe_api.orm.models import PlanService


class TestPlanService:
    def test_init(self, faker, plan, service):
        plan_id = plan.id
        service_id = service.id
        count = faker.random_int()

        plan = PlanService(plan_id=plan_id, service_id=service_id, count=count)
        assert plan.plan_id == plan_id
        assert plan.service_id == service_id
        assert plan.count == count

    def test_repr(self, plan_service):
        plan_service_str = plan_service.__repr__()
        assert plan_service_str == (
            "<PlanService("
            f"plan_id={plan_service.plan_id}, "
            f"service_id={plan_service.service_id}, "
            f"count={plan_service.count}, "
            f"added_at={plan_service.added_at}, "
            f"updated_at={plan_service.updated_at}"
            ")>"
        )
