"""
Test module of the endpoints /admin/projects/{project_id}/plan/artifact/runs
"""

from fastapi import status

from ei.cmpe.cmpe_api.schemas import RunRead


def test_deploy(
    mock_validate_jwt,
    mock_can_deploy_to_prod,
    mock_tfe_connector_create_workspace,
    mock_rename_archive_tfvars_file,
    terraform_handler,
    mock_astro_connector_get_user,
    mock_artifact_archive_handler_download,
    artifact_with_artifactory_url,
    base_artifact_handler,
    base_artifact_archive_handler,
    mock_tfe_handler_create_run,
    mock_tfe_handler_get_workspace,
    mock_background_tasks_add_task,
    mock_push_archive,
    faker,
    headers,
    client,
):
    artifact_id = artifact_with_artifactory_url.artifact_id
    stage = artifact_with_artifactory_url.stage.value
    response = client.post(f"/admin/projects/plan/artifact/{artifact_id}/runs/{stage}", headers=headers)
    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    run = RunRead(**data)
    assert isinstance(run, RunRead)


def test_fetch_runs(
    mock_astro_connector_get_user, mock_validate_jwt, artifact_in_db, plan_in_db, run_in_db, headers, client
):
    artifact_id = artifact_in_db.id

    response = client.get(f"/admin/projects/plan/artifact/{artifact_id}/runs/", headers=headers)

    assert response.status_code == 200
    data = response.json()
    for d in data:
        RunRead(**d)


def test_get_run(mock_astro_connector_get_user, mock_validate_jwt, artifact_in_db, run_in_db, headers, client):
    artifact_id = artifact_in_db.id
    run_id = run_in_db.id

    response = client.get(f"/admin/projects/plan/artifact/{artifact_id}/runs/{run_id}", headers=headers)
    assert response.status_code == 200
    data = response.json()
    RunRead(**data)
