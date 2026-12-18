"""
Test module of the endpoints /projects/{project_id}/plan
"""

from fastapi import status
from pytest import fail

from ei.cmpe.cmpe_api.schemas import ArtifactBaseRead, ArtifactRead, PlanRead


def test_delete_plan(mock_astro_handler_get_user_allowed, mock_validate_jwt, faker, plan_in_db, headers, client):
    plan_id = plan_in_db.id

    response = client.delete(f"/projects/plan/{plan_id}", headers=headers)
    assert response.status_code == status.HTTP_204_NO_CONTENT
    assert not response.text


def test_get_plan(
    mock_astro_handler_get_user_allowed, mock_validate_jwt, faker, plan_in_db, plan_service_in_db, headers, client
):
    plan_id = plan_in_db.id

    response = client.get(f"/projects/plan/{plan_id}", headers=headers)
    assert response.status_code == 200
    data = response.json()

    PlanRead(**data)
    assert "project_id" in data
    assert "id" in data
    assert "services" in data


def test_build_artifact(
    mock_astro_handler_get_user_allowed,
    init_artifact_path_env_var,
    mock_validate_jwt,
    mock_artifactory_handler_get_archive,
    plan_in_db,
    plan_service_in_db,
    headers,
    client,
):
    plan_id = plan_in_db.id
    response = client.post(f"/projects/plan/{plan_id}/build/", headers=headers)

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    try:
        ArtifactRead(**data)  # Should NOT raise a Validation Error
    except Exception as e:
        raise fail(f"Unexpected Exception : {e}")


def test_fetch_artifacts(
    mock_astro_handler_get_user_allowed, mock_validate_jwt, plan_in_db, artifact_in_db, headers, client
):
    plan_id = plan_in_db.id
    response = client.get(f"/projects/plan/{plan_id}/artifacts", headers=headers)
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert len(data) >= 1
    for d in data:
        ArtifactBaseRead(**d)
