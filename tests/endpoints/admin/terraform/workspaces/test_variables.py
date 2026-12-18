"""
Test module of admin/terraform/{stage}/workspaces/.../vars endpoints
"""

from fastapi import status


def test_create_workspace_variable(
    faker,
    mock_astro_handler_get_user,
    mock_validate_jwt,
    mock_tfe_handler_create_workspace_variable,
    headers,
    stage,
    client,
):
    workspace_id = faker.word()
    service = faker.word()
    name = faker.word()
    description = faker.sentence()
    hcl = faker.boolean()
    sensitive = faker.boolean()
    value = faker.word()
    stage = stage.value

    response = client.post(
        f"/admin/terraform/{stage}/workspaces/{workspace_id}/vars",
        headers=headers,
        json={
            "service": service,
            "name": name,
            "description": description,
            "hcl": hcl,
            "sensitive": sensitive,
            "value": value,
        },
    )
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data
    assert "id" in data
    assert "attributes" in data


def test_delete_workspace_variable(
    faker,
    mock_astro_handler_get_user,
    mock_validate_jwt,
    mock_tfe_handler_delete_workspace_variable,
    stage,
    headers,
    client,
):
    workspace_id = faker.word()
    variable_id = faker.word()
    stage = stage.value

    response = client.delete(f"/admin/terraform/{stage}/workspaces/{workspace_id}/vars/{variable_id}", headers=headers)
    assert response.status_code == status.HTTP_204_NO_CONTENT
    assert not response.content


def test_fetch_workspace_variables(
    faker,
    mock_astro_handler_get_user,
    mock_validate_jwt,
    mock_tfe_handler_list_workspace_variables,
    stage,
    headers,
    client,
):
    workspace_id = faker.word()
    stage = stage.value

    response = client.get(f"/admin/terraform/{stage}/workspaces/{workspace_id}/vars", headers=headers)
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data
    for d in data:
        assert "id" in d
        assert "attributes" in d
