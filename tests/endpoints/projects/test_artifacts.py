"""
Test module of the endpoints /projects/{project_id}/plan/artifact
"""

from fastapi import status

from ei.cmpe.cmpe_api.schemas import ArtifactRead


def test_delete_artifact(
    mock_astro_handler_get_user_allowed, mock_validate_jwt, faker, artifact_in_db, headers, client
):
    artifact_id = artifact_in_db.id

    response = client.delete(f"/projects/plan/artifact/{artifact_id}", headers=headers)

    assert response.status_code == status.HTTP_204_NO_CONTENT
    assert not response.text


def test_get_artifact(mock_astro_handler_get_user_allowed, mock_validate_jwt, faker, artifact_in_db, headers, client):
    artifact_id = artifact_in_db.id

    response = client.get(f"/projects/plan/artifact/{artifact_id}", headers=headers)
    assert response.status_code == status.HTTP_200_OK
    data = response.json()

    ArtifactRead(**data)
    assert "plan_id" in data
    assert "directory_path" in data


def test_get_artifact_form(
    mock_astro_handler_get_user_allowed,
    mock_validate_jwt,
    faker,
    artifact_in_db,
    artifact_with_hcl_files,
    headers,
    client,
):
    artifact_id = artifact_in_db.id

    response = client.get(f"/projects/plan/artifact/{artifact_id}/form", headers=headers)

    assert response.status_code == status.HTTP_200_OK
    assert not response.json()


def test_validate_artifact(
    mock_astro_handler_get_user_allowed,
    mock_validate_jwt,
    mock_artifactory_handler_post_archive,
    faker,
    artifact_in_db,
    headers,
    client,
):
    artifact_id = artifact_in_db.id

    response = client.post(f"/projects/plan/artifact/{artifact_id}/validate", headers=headers)
    assert response.status_code == status.HTTP_200_OK
    data = response.json()

    ArtifactRead(**data)
    assert "plan_id" in data
    assert "directory_path" in data
    assert "added_at" in data
    assert "artifact_archives" in data
