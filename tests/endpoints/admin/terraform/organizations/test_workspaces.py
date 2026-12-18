"""
Test module of admin/terraform/{stage}/organizations/.../workspaces endpoints
"""

from fastapi import status


def test_create_workspace(
    faker, mock_astro_handler_get_user, mock_validate_jwt, mock_tfe_handler_create_workspace, stage, headers, client
):
    organization_name = faker.word()
    workspace_name = faker.word()
    description = faker.sentence()
    tfe_project_id = faker.word()
    stage = stage.value

    payload = {"name": workspace_name, "description": description}

    response = client.post(
        f"/admin/terraform/{stage}/organizations/{organization_name}/workspaces",
        params={"tfe_project_id": tfe_project_id},
        headers=headers,
        json=payload,
    )
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data
    assert "id" in data
    assert "attributes" in data
    mock_tfe_handler_create_workspace.assert_called_once()


def test_fetch_workspaces(
    faker, mock_astro_handler_get_user, mock_validate_jwt, mock_tfe_handler_list_workspaces, stage, headers, client
):
    organization_name = faker.word()
    stage = stage.value
    response = client.get(f"/admin/terraform/{stage}/organizations/{organization_name}/workspaces", headers=headers)
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data
    for d in data:
        assert "id" in d
        assert "attributes" in d


def test_get_workspace(
    faker, mock_astro_handler_get_user, mock_validate_jwt, mock_tfe_handler_get_workspace, stage, headers, client
):
    organization_name = faker.word()
    workspace_id = faker.word()
    stage = stage.value
    response = client.get(
        f"/admin/terraform/{stage}/organizations/{organization_name}/workspaces/{workspace_id}", headers=headers
    )
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data
    assert "id" in data
    assert "attributes" in data


def test_update_workspace(
    faker, mock_astro_handler_get_user, mock_validate_jwt, mock_tfe_handler_update_workspace, stage, headers, client
):
    organization_name = faker.word()
    workspace_name = faker.word()
    name = faker.word()
    description = faker.sentence()
    stage = stage.value

    response = client.put(
        f"/admin/terraform/{stage}/organizations/{organization_name}/workspaces/{workspace_name}",
        headers=headers,
        json={"name": name, "description": description},
    )
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data
    assert "id" in data
    assert "attributes" in data
    mock_tfe_handler_update_workspace.assert_called_once()
