"""
Test module of admin/terraform/{stage}/projects endpoints
"""

from fastapi import status


def test_delete_project(
    faker, mock_astro_handler_get_user, mock_validate_jwt, mock_tfe_handler_delete_project, stage, headers, client
):
    project_id = faker.word()
    stage = stage.value
    response = client.delete(f"/admin/terraform/{stage}/projects/{project_id}", headers=headers)
    assert response.status_code == status.HTTP_204_NO_CONTENT
    assert not response.content


def test_get_project(
    faker, mock_astro_handler_get_user, mock_validate_jwt, mock_tfe_handler_get_project, stage, headers, client
):
    project_id = faker.word()
    stage = stage.value
    response = client.get(f"/admin/terraform/{stage}/projects/{project_id}", headers=headers)
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data
    assert "id" in data


def test_update_project(
    faker, mock_astro_handler_get_user, mock_validate_jwt, mock_tfe_handler_update_project, stage, headers, client
):
    project_id = faker.word()
    name = faker.pystr(min_chars=3, max_chars=20)  # min_length=3 exigé par ProjectAttributesCommon
    description = faker.sentence()
    stage = stage.value
    response = client.patch(
        f"/admin/terraform/{stage}/projects/{project_id}",
        headers=headers,
        json={"name": name, "description": description},
    )
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data
    assert "id" in data
    assert "attributes" in data
