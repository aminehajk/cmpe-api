"""
Test module for the endpoint : /status/
"""

from fastapi import status

from ei.cmpe.cmpe_api.config import get_terraform_settings


def test_get_status(client):
    response = client.get("/status")

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["status"] == "OK"
    assert "version" in data


def test_get_artifactory_status(mock_artifactory_connector_ping, client):
    response = client.get("/status/artifactory")

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data == {"status": "OK"}
    mock_artifactory_connector_ping.assert_called_once()


def test_get_astro_status(mock_astro_connector_get_structure_from_origin_code, client):
    response = client.get("/status/astro")

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data == {"status": "OK"}
    mock_astro_connector_get_structure_from_origin_code.assert_called_once()


def test_get_database_status(client):
    response = client.get("/status/database")

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data == {"status": "OK"}


def test_get_health_check(
    client,
    mock_artifactory_connector_ping,
    mock_astro_connector_get_structure_from_origin_code,
    mock_vault_login,
    mock_vault_get_secret_from_vault,
):
    response = client.get("/status/health_check")

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data == {"artifactory": "OK", "astro": "OK", "database": "OK", "vault": "OK"}
    mock_artifactory_connector_ping.assert_called_once()
    mock_astro_connector_get_structure_from_origin_code.assert_called_once()
    mock_vault_login.assert_called_once()


def test_get_terraform_status(
    client,
    mock_tfe_connector_get_account_details,
    mock_vault_get_secret_from_vault,
):
    tf_settings = get_terraform_settings()

    response = client.get("/status/terraform")

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    for key, val in iter(tf_settings):
        assert key in data
    assert mock_tfe_connector_get_account_details.call_count > 1


def test_get_terraform_status_stage(
    stage, client, mock_tfe_connector_get_account_details, mock_vault_get_secret_from_vault
):
    stage = stage.value
    response = client.get(f"/status/terraform/{stage}")

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data == {"status": "OK"}
    mock_tfe_connector_get_account_details.assert_called_once()


def test_get_vault_status(mock_vault_login, client):
    response = client.get("/status/vault")

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data == {"status": "OK"}
    mock_vault_login.assert_called_once()
