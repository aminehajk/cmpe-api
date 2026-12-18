"""
Test module of ArtifactCRUD
"""


class TestArtifactArchiveCRUD:
    def test_add(self, session, faker, artifact_in_db, artifact_archive_crud, stage):
        artifact_id = artifact_in_db.id

        artifact_archive = artifact_archive_crud.add(artifact_id=artifact_id, stage=stage)
        assert artifact_archive in session
        assert artifact_archive.artifact_id == artifact_id
        assert artifact_archive.artifactory_url is None
        assert artifact_archive.input_request is None
        assert artifact_archive.stage == stage

    def test_delete(self, artifact_archive_in_db, artifact_archive_crud):
        artifact_archive_crud.delete(artifact_archive_in_db)
        artifact_archive_crud.commit()
        artifact_archive = artifact_archive_crud.get(artifact_archive_id=artifact_archive_in_db.id)
        assert artifact_archive is None

    def test_fetch(self, artifact_archive_in_db, artifact_archive_crud):
        artifact_id = artifact_archive_in_db.artifact_id
        artifact_archives = artifact_archive_crud.fetch(artifact_id=artifact_id)
        assert artifact_archives
        assert len(artifact_archives) > 0
        assert artifact_archive_in_db in artifact_archives

    def test_fetch_empty(self, faker, artifact_archive_crud):
        artifact_id = faker.random_int()
        artifact_archives = artifact_archive_crud.fetch(artifact_id=artifact_id)
        assert not artifact_archives

    def test_get(self, artifact_archive_in_db, artifact_archive_crud):
        artifact_archive_id = artifact_archive_in_db.id
        artifactory_url = artifact_archive_in_db.artifactory_url
        input_request = artifact_archive_in_db.input_request

        artifact_archive = artifact_archive_crud.get(artifact_archive_id=artifact_archive_id)
        assert artifact_archive
        assert artifact_archive.id == artifact_archive_id
        assert artifact_archive.artifactory_url == artifactory_url
        assert artifact_archive.input_request == input_request
