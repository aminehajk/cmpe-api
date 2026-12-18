"""
Test module of Plan model
"""

from ei.cmpe.cmpe_api.orm.models import Plan


class TestPlan:
    def test_init(self, faker, project):
        project_id = project.id

        plan = Plan(project_id=project_id)
        assert plan.project_id == project.id

    def test_repr(self, plan):
        plan_str = plan.__repr__()
        assert plan_str == (
            "<Plan("
            f"id={plan.id}, "
            f"project_id={plan.project_id}, "
            f"added_at={plan.added_at}, "
            f"updated_at={plan.updated_at}"
            ")>"
        )
