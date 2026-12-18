"""
Module for Artifact related test fixtures
"""

import tarfile
import tempfile
from pathlib import Path

from pytest import fixture

from ei.cmpe.cmpe_api.orm.crud import ArtifactArchiveCRUD
from ei.cmpe.cmpe_api.orm.models import ArtifactArchive


@fixture
def make_artifact_input_request(faker):
    input_request = {}
    selected_variable_names = ["db_name", "db_port", "db_user"]
    for var_name in selected_variable_names:
        input_request[var_name] = {
            "type": "string",
            "default": faker.word(),
            "description": faker.sentence(),
            "required": faker.boolean(),
        }
    return input_request


@fixture
def artifact_archive_with_input_request(
    faker, session, artifact_archive_in_db, make_artifact_input_request
) -> ArtifactArchive:
    input_request = make_artifact_input_request
    artifact_archive_in_db.input_request = input_request
    session.commit()
    return artifact_archive_in_db


@fixture
def artifact_archive(faker, artifact) -> ArtifactArchive:
    yield ArtifactArchive(artifact_id=artifact.id)


@fixture
def artifact_archive_crud(session) -> ArtifactArchiveCRUD:
    yield ArtifactArchiveCRUD(session)


@fixture
def artifact_archive_in_db(faker, artifact_in_db, artifact_archive_crud, stage) -> ArtifactArchive:
    artifact_archive = artifact_archive_crud.add(artifact_id=artifact_in_db.id, stage=stage)
    artifact_archive_crud.commit()

    yield artifact_archive

    artifact_archive_crud.delete(artifact_archive)
    artifact_archive_crud.commit()


@fixture
def artifact_with_artifactory_url(session, artifact_archive_with_input_request, archive_path_1) -> ArtifactArchive:
    artifactory_url = str(archive_path_1)
    artifact_archive_with_input_request.artifactory_url = artifactory_url
    session.commit()
    yield artifact_archive_with_input_request


@fixture
def create_tfvars_file():
    """Fixture to create a temporary tar.gz archive with a specific file."""
    file_name = "terraform." + "dev" + ".tfvars"

    def _create_tfvars_file(file_name):
        with tempfile.NamedTemporaryFile(suffix=".tar.gz", delete=False) as temp_archive:
            temp_dir = tempfile.mkdtemp()
            temp_file_path = Path(temp_dir) / file_name
            temp_file_path.write_text("dummy content")

            with tarfile.open(temp_archive.name, "w:gz") as tar:
                tar.add(temp_file_path, arcname=file_name)

            return temp_archive.name

    return _create_tfvars_file
