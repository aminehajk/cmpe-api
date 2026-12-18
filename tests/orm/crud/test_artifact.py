"""
Test module of ArtifactCRUD
"""


class TestArtifactCRUD:
    def test_add(self, session, faker, plan_in_db, artifact_crud):
        plan_id = plan_in_db.id

        artifact = artifact_crud.add(plan_id=plan_id)
        assert artifact in session
        assert artifact.plan_id == plan_id
        assert artifact.directory_path is None

    def test_delete(self, artifact_in_db, artifact_crud):
        artifact_crud.delete(artifact_in_db)
        artifact_crud.commit()
        artifact = artifact_crud.get(artifact_id=artifact_in_db.id)
        assert artifact is None

    def test_fetch(self, artifact_in_db, artifact_crud):
        artifacts = artifact_crud.fetch()
        assert artifacts
        assert len(artifacts) > 0
        assert artifact_in_db in artifacts

    def test_fetch_empty(self, artifact_crud):
        artifacts = artifact_crud.fetch()
        assert not artifacts

    def test_get(self, artifact_in_db, artifact_crud):
        artifact_id = artifact_in_db.id

        artifact = artifact_crud.get(artifact_id=artifact_id)
        assert artifact
        assert artifact.id == artifact_id
