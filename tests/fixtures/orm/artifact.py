"""
Module for Artifact related test fixtures
"""

import os
import shutil
import tempfile
from pathlib import Path

from pytest import fixture

from ei.cmpe.cmpe_api.orm.crud import ArtifactCRUD
from ei.cmpe.cmpe_api.orm.models import Artifact


@fixture
def artifact(faker, plan) -> Artifact:
    yield Artifact(plan_id=plan.id)


@fixture
def artifact_crud(session) -> ArtifactCRUD:
    yield ArtifactCRUD(session)


@fixture
def artifact_in_db(faker, plan_in_db, artifact_crud) -> Artifact:
    artifact = artifact_crud.add(plan_id=plan_in_db.id)
    artifact_crud.commit()

    yield artifact

    artifact_crud.delete(artifact)
    artifact_crud.commit()


@fixture
def make_temp_archive(
    faker,
    archive_path_1,
) -> Path:
    temp_dir = tempfile.gettempdir()
    temp_path = Path(temp_dir, f"{faker.text()}.tar.gz")
    shutil.copy(archive_path_1, temp_path)
    yield temp_path


@fixture
def artifact_with_temp_dir(session, artifact_in_db, artifact_handler) -> Artifact:
    temp_dir = tempfile.mkdtemp()
    os.environ["ARTIFACT_BASE_PATH"] = str(temp_dir)
    directory_name = artifact_in_db.plan.project.name
    artifact_in_db.directory_path = artifact_handler.create_directory(directory_name)
    session.commit()
    yield artifact_in_db
    shutil.rmtree(temp_dir)


@fixture
def artifact_with_file(artifact_with_temp_dir) -> Artifact:
    directory_path = artifact_with_temp_dir.directory_path
    with open(Path(directory_path, "terraform.tfvars"), "w"):
        pass
    yield artifact_with_temp_dir


@fixture
def artifact_with_hcl_files(artifact_with_temp_dir, main_path, providers_path, variables_path) -> Artifact:
    directory_path = artifact_with_temp_dir.directory_path
    shutil.copy(main_path, Path(directory_path, "main.tf"))
    shutil.copy(providers_path, Path(directory_path, "providers.tf"))
    shutil.copy(variables_path, Path(directory_path, "variables.tf"))
    yield artifact_with_temp_dir


@fixture
def artifact_with_variables(session, variables_tf_1, artifact_with_temp_dir) -> Artifact:
    directory_path = artifact_with_temp_dir.directory_path
    with open(Path(directory_path, "variables.tf"), "w") as f:
        f.write(variables_tf_1)
    yield artifact_with_temp_dir
