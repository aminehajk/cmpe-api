from fastapi import status
from pytest import fail

from ei.cmpe.cmpe_api.schemas import ServiceRead, TeamToServiceTeamOnlyRead
from ei.cmpe.cmpe_api.orm.types import StageEnum


def test_create_service(
    make_service_input_form,
    mock_astro_connector_get_user,
    mock_validate_jwt,
    faker,
    platform,
    service_category,
    tool,
    astro_team_in_db,
    headers,
    client,
    service_stage,
):
    response = client.post(
        "/admin/services",
        headers=headers,
        json={
            "name": faker.word(),
            "artifactory_url": faker.uri(),
            "version": "v1.0",
            "input_form": make_service_input_form(),
            "owner_team_name": astro_team_in_db.name,
            "platform": platform,
            "tool": tool,
            "category": service_category,
            "pipeline": faker.word(),
            "stage": StageEnum.PRD,
        },
    )

    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()

    try:
        ServiceRead(**data)  # Should NOT raise a Validation Error
    except Exception as e:
        raise fail(f"Unexpected Exception : {e}")


def test_fetch_services(mock_astro_connector_get_user, mock_validate_jwt, service_in_db, headers, client):
    response = client.get("/admin/services", headers=headers)
    assert response.status_code == status.HTTP_200_OK
    data = response.json()

    assert len(data) >= 1
    try:
        for d in data:
            ServiceRead(**d)
    except Exception as e:
        raise fail(f"Unexpected Exception : {e}")


def test_delete_service(mock_astro_connector_get_user, mock_validate_jwt, service_in_db, headers, client):
    response = client.delete(f"/admin/services/{service_in_db.id}", headers=headers)
    assert response.status_code == status.HTTP_204_NO_CONTENT
    assert not response.text


def test_get_service(mock_astro_connector_get_user, mock_validate_jwt, service_in_db, headers, client):
    response = client.get(f"/admin/services/{service_in_db.id}", headers=headers)
    assert response.status_code == 200
    data = response.json()
    try:
        ServiceRead(**data)  # Should NOT raise a Validation Error
    except Exception as e:
        raise fail(f"Unexpected Exception : {e}")


def test_get_service_versions(faker, mock_astro_connector_get_user, mock_validate_jwt, service_in_db, headers, client):
    service_name = service_in_db.name
    response = client.get(
        f"/admin/services/{service_name}/versions",
        headers=headers,
    )
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data


def test_get_service_input_form(mock_astro_connector_get_user, mock_validate_jwt, service_in_db, headers, client):
    response = client.get(f"/admin/services/{service_in_db.id}/variables", headers=headers)
    assert response.status_code == 200
    data = response.json()

    assert data
    assert len(data) > 0

    for d in data:
        assert "name" in d
        assert "type" in d
        assert "description" in d


def test_get_service_teams(
    mock_astro_connector_get_user, mock_validate_jwt, service_in_db, team_to_service_in_db, headers, client
):
    response = client.get(
        f"/admin/services/{service_in_db.id}/teams",
        headers=headers,
    )
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    try:
        for d in data:
            TeamToServiceTeamOnlyRead(**d)  # Should NOT raise a Validation Error
    except Exception as e:
        raise fail(f"Unexpected Exception : {e}")


def test_update_service(
    mock_astro_connector_get_user,
    mock_validate_jwt,
    make_service_input_form,
    faker,
    astro_team_in_db,
    service_in_db,
    platform,
    service_category,
    tool,
    headers,
    client,
    service_stage,
):
    new_name = faker.word()
    new_artifactory_url = faker.uri()
    new_input_form = make_service_input_form()
    new_pipeline = faker.word()

    response = client.put(
        f"/admin/services/{service_in_db.id}",
        headers=headers,
        json={
            "name": new_name,
            "artifactory_url": new_artifactory_url,
            "input_form": new_input_form,
            "version": "v1.0",
            "owner_team_name": astro_team_in_db.name,
            "platform": platform,
            "tool": tool,
            "category": service_category,
            "pipeline": new_pipeline,
            "stage": service_stage,
        },
    )

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    try:
        service = ServiceRead(**data)  # Should NOT raise a Validation Error
    except Exception as e:
        raise fail(f"Unexpected Exception : {e}")
    assert service.name == new_name
    assert str(service.artifactory_url) == new_artifactory_url
