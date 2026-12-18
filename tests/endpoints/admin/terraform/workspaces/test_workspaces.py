"""
Test module of admin/terraform/{stage}/workspaces endpoints
"""

from fastapi import status


def test_get_workspace(
    faker,
    mock_astro_handler_get_user,
    mock_validate_jwt,
    mock_tfe_handler_get_workspace_from_id,
    stage,
    headers,
    client,
):
    workspace_id = faker.word()
    stage = stage.value

    response = client.get(f"/admin/terraform/{stage}/workspaces/{workspace_id}", headers=headers)
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data
    assert "id" in data
    assert "attributes" in data


def test_update_workspace(
    faker,
    mock_astro_handler_get_user,
    mock_validate_jwt,
    mock_tfe_handler_update_workspace_from_id,
    stage,
    headers,
    client,
):
    workspace_id = faker.word()
    name = faker.word()
    description = faker.sentence()
    stage = stage.value

    response = client.put(
        f"/admin/terraform/{stage}/workspaces/{workspace_id}",
        headers=headers,
        json={"name": name, "description": description},
    )
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data
    assert "id" in data
    assert "attributes" in data
    mock_tfe_handler_update_workspace_from_id.assert_called_once()
