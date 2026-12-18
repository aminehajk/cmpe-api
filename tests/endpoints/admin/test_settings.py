"""
Test module of endpoints /admin/settings
"""

from fastapi import status
from pytest import fail

from ei.cmpe.cmpe_api.schemas import SettingsBase


def test_get_app_settings(
    mock_astro_connector_get_user,
    mock_validate_jwt,
    headers,
    client,
):
    response = client.get("/admin/settings", headers=headers)

    assert response.status_code == status.HTTP_200_OK
    data = response.json()

    try:
        SettingsBase.model_validate(data)
    except Exception as e:
        fail(f"Unexpected exception : {e}")


def test_get_terraform_app_settings(mock_astro_connector_get_user, mock_validate_jwt, headers, client):
    response = client.get("/admin/settings/terraform", headers=headers)
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data
