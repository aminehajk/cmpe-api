"""
Test module for /projects endpoints
"""

from fastapi import status
from pytest import fail

from ei.cmpe.cmpe_api.schemas import PlanRead, PlanReadBase, ProjectRead, UserProjectRead


def test_create_project(
    mock_astro_handler_get_user_allowed,
    mock_validate_jwt,
    faker,
    project_type,
    astro_team_in_db,
    robin_application_in_db,
    headers,
    client,
):
    response = client.post(
        "/projects",
        headers=headers,
        json={
            "suffix": faker.word(),
            "description": faker.sentence(),
            "administration_group": faker.word(),
            "distribution_list": faker.word(),
            "ad_organizational_unit": faker.word(),
            "ci_service_account": faker.word(),
            "responsible_team_name": astro_team_in_db.name,
            "responsible_robin_name": robin_application_in_db.name,
            "type": project_type,
            "deleted": faker.boolean(),
        },
    )

    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()

    try:
        ProjectRead(**data)  # Should NOT raise a Validation Error
    except Exception as e:
        raise fail(f"Unexpected Exception : {e}")


def test_fetch_project(mock_astro_handler_get_user_allowed, mock_validate_jwt, faker, headers, client, project_in_db):
    response = client.get("/projects", headers=headers)

    assert response.status_code == status.HTTP_200_OK
    data = response.json()

    try:
        for d in data:
            UserProjectRead(**d)  # Should NOT raise a Validation Error
    except Exception as e:
        raise fail(f"Unexpected Exception : {e}")

    assert len(data) >= 1


def test_delete_project(mock_astro_handler_get_user_allowed, mock_validate_jwt, headers, client, project_in_db):
    response = client.delete(f"/projects/{project_in_db.id}", headers=headers)

    assert response.status_code == status.HTTP_204_NO_CONTENT
    assert not response.text


def test_get_project(mock_astro_handler_get_user_allowed, mock_validate_jwt, headers, client, project_in_db):
    response = client.get(f"/projects/{project_in_db.id}", headers=headers)

    assert response.status_code == status.HTTP_200_OK
    data = response.json()

    assert data
    try:
        UserProjectRead(**data)  # Should NOT raise a Validation Error
    except Exception as e:
        raise fail(f"Unexpected Exception : {e}")


def test_update_project(
    mock_astro_handler_get_user_allowed,
    mock_validate_jwt,
    faker,
    project_type,
    astro_team_in_db,
    robin_application_in_db,
    project_in_db,
    headers,
    client,
):
    response = client.put(
        f"/projects/{project_in_db.id}",
        headers=headers,
        json={
            "suffix": faker.word(),
            "description": faker.sentence(),
            "administration_group": faker.word(),
            "distribution_list": faker.word(),
            "ad_organizational_unit": faker.word(),
            "ci_service_account": faker.word(),
            "responsible_team_name": astro_team_in_db.name,
            "responsible_robin_name": robin_application_in_db.name,
            "type": project_type,
        },
    )

    assert response.status_code == status.HTTP_200_OK
    data = response.json()

    try:
        ProjectRead(**data)  # Should NOT raise a Validation Error
    except Exception as e:
        raise fail(f"Unexpected Exception : {e}")


def test_create_plan(
    mock_astro_handler_get_user_allowed, mock_validate_jwt, faker, project_in_db, service_in_db, headers, client
):
    project_id = project_in_db.id
    service_id = service_in_db.id
    count = faker.random_int(min=1, max=5)

    response = client.post(
        f"/projects/{project_id}/plan",
        headers=headers,
        json=[
            {
                "id": service_id,
                "count": count,
            }
        ],
    )

    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()

    PlanRead(**data)
    assert "project_id" in data
    assert "id" in data
    assert "services" in data


def test_fetch_plans(
    mock_astro_handler_get_user_allowed, mock_validate_jwt, project_in_db, plan_in_db, headers, client
):
    project_id = project_in_db.id
    response = client.get(f"/projects/{project_id}/plans", headers=headers)
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert len(data) >= 1
    for d in data:
        PlanReadBase(**d)
