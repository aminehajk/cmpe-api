"""
Test module of admin/terraform/{stage}/organizations endpoints
"""

from fastapi import status


def test_fetch_organizations(
    mock_astro_handler_get_user, mock_validate_jwt, mock_tfe_handler_list_organizations, stage, headers, client
):
    stage = stage.value
    response = client.get(f"/admin/terraform/{stage}/organizations/", headers=headers)
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data
    for d in data:
        assert "id" in d


def test_get_organization(
    faker, mock_astro_handler_get_user, mock_validate_jwt, mock_tfe_handler_get_organization, stage, headers, client
):
    stage = stage.value
    name = faker.word()
    response = client.get(f"/admin/terraform/{stage}/organizations/{name}", headers=headers)
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data
    assert "id" in data
