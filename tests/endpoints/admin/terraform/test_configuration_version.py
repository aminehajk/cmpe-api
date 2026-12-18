"""
Test module of admin/terraform/{stage/}configuration-versions endpoints
"""

from fastapi import status


def test_get_configuration_version(
    faker,
    mock_astro_handler_get_user,
    mock_validate_jwt,
    mock_tfe_handler_get_configuration_version,
    stage,
    headers,
    client,
):
    configuration_version_id = faker.word()
    stage = stage.value

    response = client.get(
        f"/admin/terraform/{stage}/configuration-versions/{configuration_version_id}", headers=headers
    )
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data
    assert "id" in data
    assert "attributes" in data
