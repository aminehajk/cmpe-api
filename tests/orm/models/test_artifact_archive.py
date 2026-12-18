"""
Test module of ArtifactArchive model
"""

from ei.cmpe.cmpe_api.orm.models import ArtifactArchive


class TestArtifactArchive:
    def test_init(self, faker, artifact, stage, make_artifact_input_request):
        artifact_id = artifact.id
        artifactory_url = faker.uri()
        input_request = make_artifact_input_request

        artifact_archive = ArtifactArchive(
            artifact_id=artifact_id, artifactory_url=artifactory_url, input_request=input_request, stage=stage
        )
        assert artifact_archive.artifact_id == artifact_id
        assert artifact_archive.artifactory_url == artifactory_url
        assert artifact_archive.input_request == input_request
        assert artifact_archive.stage == stage

    def test_repr(self, artifact_archive):
        artifact_archive_str = artifact_archive.__repr__()
        assert artifact_archive_str == (
            "<ArtifactArchive("
            f"id={artifact_archive.id}, "
            f"artifact_id={artifact_archive.artifact_id}, "
            f"artifactory_url={artifact_archive.artifactory_url}, "
            f"input_request={artifact_archive.input_request}, "
            f"stage={artifact_archive.stage}, "
            f"added_at={artifact_archive.added_at}, "
            f"updated_at={artifact_archive.updated_at}"
            ")>"
        )
