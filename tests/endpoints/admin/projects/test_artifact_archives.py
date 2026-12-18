"""
Test module of the endpoints /admin/projects/plan/artifact/archive/{artifact_archive_id}
"""

from fastapi import status

from ei.cmpe.cmpe_api.schemas import ArtifactArchiveRead


def test_download_artifact(
    mock_astro_connector_get_user,
    mock_validate_jwt,
    artifact_with_artifactory_url,
    mock_artifactory_handler_get_archive,
    headers,
    client,
):
    artifact_archive_id = artifact_with_artifactory_url.id

    response = client.get(f"/admin/projects/plan/artifact/archive/{artifact_archive_id}/download", headers=headers)

    assert response.status_code == status.HTTP_200_OK
    assert response.content


def test_delete_artifact(
    mock_astro_connector_get_user, mock_validate_jwt, faker, headers, client, artifact_archive_in_db
):
    artifact_archive_id = artifact_archive_in_db.id

    response = client.delete(f"/admin/projects/plan/artifact/archive/{artifact_archive_id}", headers=headers)
    assert response.status_code == status.HTTP_204_NO_CONTENT
    assert not response.text


def test_get_artifact(mock_astro_connector_get_user, mock_validate_jwt, artifact_archive_in_db, headers, client):
    artifact_archive_id = artifact_archive_in_db.id

    response = client.get(f"/admin/projects/plan/artifact/archive/{artifact_archive_id}", headers=headers)
    assert response.status_code == status.HTTP_200_OK
    data = response.json()

    ArtifactArchiveRead(**data)
    assert "artifact_id" in data
    assert "stage" in data
    assert "id" in data
