"""
Test module of admin/terraform/{stage}/organizations/.../projects endpoints
"""

from fastapi import status


def test_create_project(
    faker, mock_astro_handler_get_user, mock_validate_jwt, mock_tfe_handler_create_project, stage, headers, client
):
    organization_name = faker.word()
    name = faker.word()
    description = faker.sentence()
    stage = stage.value
    response = client.post(
        f"/admin/terraform/{stage}/organizations/{organization_name}/projects",
        headers=headers,
        json={"name": name, "description": description},
    )
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data
    assert "id" in data
    assert "attributes" in data


def test_fetch_projects(
    faker, mock_astro_handler_get_user, mock_validate_jwt, mock_tfe_handler_list_projects, stage, headers, client
):
    organization_name = faker.word()
    stage = stage.value
    response = client.get(f"/admin/terraform/{stage}/organizations/{organization_name}/projects", headers=headers)
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data
    for d in data:
        assert "id" in d
