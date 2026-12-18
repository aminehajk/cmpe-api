"""
Test module of admin/terraform/{stage}/workspaces/.../configuration-versions endpoints
"""

from fastapi import status


def test_fetch_configuration_versions(
    faker,
    mock_astro_handler_get_user,
    mock_validate_jwt,
    mock_tfe_handler_list_configuration_versions,
    stage,
    headers,
    client,
):
    workspace_id = faker.word()
    stage = stage.value

    response = client.get(f"/admin/terraform/{stage}/workspaces/{workspace_id}/configuration-versions", headers=headers)
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data
    for d in data:
        assert "id" in d
        assert "attributes" in d
