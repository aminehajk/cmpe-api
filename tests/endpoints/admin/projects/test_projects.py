"""
Test module of the endpoints /admin/projects
"""

import random

from fastapi import status
from pytest import fail, mark

from ei.cmpe.cmpe_api.schemas import PlanRead, PlanReadBase, ProjectRead


def test_create_project(
    mock_astro_connector_get_user,
    mock_validate_jwt,
    faker,
    headers,
    client,
    project_type,
    astro_team_in_db,
    robin_application_in_db,
):
    response = client.post(
        "/admin/projects",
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

    assert "suffix" in data
    assert "description" in data
    assert "administration_group" in data
    assert "distribution_list" in data
    assert "ad_organizational_unit" in data
    assert "ci_service_account" in data
    assert "created_by" in data
    assert "last_updated_by" in data
    assert "responsible_team_name" in data
    assert "responsible_robin_name" in data
    assert "type" in data
    assert "id" in data
    assert "name" in data
    assert "deleted" in data
    assert "added_at" in data
    assert "updated_at" in data


@mark.parametrize("astro_teams_in_db, projects_in_db", [(10, 10)], indirect=True)
def test_fetch_projects(
    mock_astro_connector_get_user, mock_validate_jwt, astro_teams_in_db, projects_in_db, headers, client
):
    response = client.get("/admin/projects", headers=headers)
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data
    assert len(data) >= len(projects_in_db)


def test_delete_project(mock_astro_connector_get_user, mock_validate_jwt, project_in_db, headers, client):
    response = client.delete(f"/admin/projects/{project_in_db.id}", headers=headers)
    assert response.status_code == status.HTTP_204_NO_CONTENT
    assert not response.text


@mark.parametrize("astro_teams_in_db, projects_in_db", [(10, 10)], indirect=True)
def test_get_project(
    mock_astro_connector_get_user, mock_validate_jwt, astro_teams_in_db, projects_in_db, headers, client
):
    project_in_db = random.choice(projects_in_db)

    response = client.get(f"/admin/projects/{project_in_db.id}", headers=headers)
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    try:
        ProjectRead(**data)  # Should NOT raise a Validation Error
    except Exception as e:
        raise fail(f"Unexpected Exception : {e}")


def test_update_project(
    mock_astro_connector_get_user,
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
        f"/admin/projects/{project_in_db.id}",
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
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    try:
        ProjectRead(**data)  # Should NOT raise a Validation Error
    except Exception as e:
        raise fail(f"Unexpected Exception : {e}")


def test_create_plan(
    mock_astro_connector_get_user, mock_validate_jwt, faker, headers, client, project_in_db, service_in_db
):
    project_id = project_in_db.id
    service_id = service_in_db.id
    count = faker.random_int(min=1, max=5)

    response = client.post(
        f"/admin/projects/{project_id}/plan",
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


def test_fetch_plans(mock_astro_connector_get_user, mock_validate_jwt, project_in_db, plan_in_db, headers, client):
    project_id = project_in_db.id
    response = client.get(f"/admin/projects/{project_id}/plans", headers=headers)
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert len(data) >= 1
    for d in data:
        PlanReadBase(**d)
