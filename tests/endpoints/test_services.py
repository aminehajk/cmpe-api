"""
Test module of /services endpoints
"""

from fastapi import status
from pytest import fail

from ei.cmpe.cmpe_api.schemas import ServiceVariable, UserServiceRead


def test_fetch_services(mock_astro_handler_get_user_allowed, team_to_service_in_db, mock_validate_jwt, headers, client):
    response = client.get("/services/", headers=headers)
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data
    try:
        for d in data:
            UserServiceRead(**d)  # Should NOT raise a Validation Error
    except Exception as e:
        raise fail(f"Unexpected Exception : {e}")


def test_get_service(faker, mock_astro_handler_get_user_allowed, mock_validate_jwt, service_in_db, headers, client):
    service_id = service_in_db.id

    response = client.get(f"/services/{service_id}", headers=headers)
    assert response.status_code == status.HTTP_200_OK
    data = response.json()

    assert data
    UserServiceRead(**data)


def test_get_service_versions(
    faker, mock_astro_handler_get_user_allowed, mock_validate_jwt, service_in_db, astro_team_in_db, headers, client
):
    service_name = service_in_db.name
    response = client.get(
        f"/services/{service_name}/versions",
        headers=headers,
    )
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data


def test_get_service_form(
    mock_astro_handler_get_user_allowed,
    mock_validate_jwt,
    astro_team_in_db,
    service_in_db,
    team_to_service_in_db,
    headers,
    client,
):
    response = client.get(f"/services/{service_in_db.id}/form", headers=headers)
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    for d in data:
        ServiceVariable(**d)
