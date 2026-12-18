"""
Test module of the endpoints /admin/projects/{project_id}/plan/artifact
"""

from fastapi import status

from ei.cmpe.cmpe_api.schemas import ArtifactRead


def test_delete_artifact(mock_astro_connector_get_user, mock_validate_jwt, faker, headers, client, artifact_in_db):
    artifact_id = artifact_in_db.id

    response = client.delete(f"/admin/projects/plan/artifact/{artifact_id}", headers=headers)
    assert response.status_code == status.HTTP_204_NO_CONTENT
    assert not response.text


def test_get_artifact(mock_astro_connector_get_user, mock_validate_jwt, artifact_in_db, headers, client):
    artifact_id = artifact_in_db.id

    response = client.get(f"/admin/projects/plan/artifact/{artifact_id}", headers=headers)
    assert response.status_code == status.HTTP_200_OK
    data = response.json()

    ArtifactRead(**data)
    assert "plan_id" in data
    assert "directory_path" in data
    assert "added_at" in data


def test_get_artifact_file(
    faker,
    mock_astro_connector_get_user,
    mock_validate_jwt,
    artifact_in_db,
    plan_in_db,
    artifact_with_hcl_files,
    headers,
    client,
):
    artifact_id = artifact_in_db.id
    file = faker.random_element(["main.tf", "providers.tf", "variables.tf"])

    response = client.get(f"/admin/projects/plan/artifact/{artifact_id}/file/{file}", headers=headers)

    assert response.status_code == status.HTTP_200_OK
    assert response.content


def test_get_artifact_user_form(
    mock_astro_connector_get_user,
    mock_validate_jwt,
    artifact_in_db,
    plan_in_db,
    artifact_with_hcl_files,
    headers,
    client,
):
    artifact_id = artifact_in_db.id

    response = client.get(f"/admin/projects/plan/artifact/{artifact_id}/form", headers=headers)

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert not data


def test_validate_artifact(
    faker,
    mock_astro_connector_get_user,
    mock_validate_jwt,
    mock_artifactory_handler_post_archive,
    artifact_in_db,
    headers,
    client,
):
    artifact_id = artifact_in_db.id

    response = client.post(f"/admin/projects/plan/artifact/{artifact_id}/validate", headers=headers)

    assert response.status_code == status.HTTP_200_OK
    data = response.json()

    ArtifactRead(**data)
    assert "plan_id" in data
    assert "directory_path" in data
    assert "added_at" in data
    assert "artifact_archives" in data
