"""
Test module of admin/terraform/{stage}/workspaces/.../runs endpoints
"""

from fastapi import status


def test_fetch_runs(
    faker, mock_astro_handler_get_user, mock_validate_jwt, mock_tfe_handler_list_runs, stage, headers, client
):
    workspace_id = faker.word()
    stage = stage.value

    response = client.get(f"/admin/terraform/{stage}/workspaces/{workspace_id}/runs", headers=headers)
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data
    for d in data:
        assert "id" in d
        assert "attributes" in d
