"""
Test module of Artifact model
"""

from ei.cmpe.cmpe_api.orm.models import Artifact


class TestArtifact:
    def test_init(self, faker, plan):
        plan_id = plan.id
        directory_path = faker.file_path(extension=[])

        artifact = Artifact(
            plan_id=plan_id,
            directory_path=directory_path,
        )
        assert artifact.plan_id == plan_id
        assert artifact.directory_path == directory_path

    def test_repr(self, artifact):
        artifact_str = artifact.__repr__()
        assert artifact_str == (
            "<Artifact("
            f"id={artifact.id}, "
            f"plan_id={artifact.plan_id}, "
            f"directory_path={artifact.directory_path}, "
            f"validated={artifact.validated}, "
            f"added_at={artifact.added_at}, "
            f"updated_at={artifact.updated_at}"
            ")>"
        )
