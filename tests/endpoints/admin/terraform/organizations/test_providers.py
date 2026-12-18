"""
Test module of admin/terraform/{stage}/organizations/.../providers endpoints
"""

from fastapi import status


def test_fetch_providers(
    faker,
    mock_astro_handler_get_user,
    mock_validate_jwt,
    mock_tfe_handler_list_registry_providers,
    stage,
    headers,
    client,
):
    organization_name = faker.word()
    stage = stage.value
    response = client.get(f"/admin/terraform/{stage}/organizations/{organization_name}/providers", headers=headers)
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data
    for d in data:
        assert "id" in d
        assert "attributes" in d
