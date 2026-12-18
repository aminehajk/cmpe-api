"""
Test module of the endpoints /projects/{project_id}/plan/artifact/runs
"""

from fastapi import status

from ei.cmpe.cmpe_api.schemas import RunRead


def test_deploy(
    faker,
    mock_tfe_connector_create_workspace,
    mock_validate_jwt,
    mock_can_deploy_to_prod,
    mock_rename_archive_tfvars_file,
    terraform_handler,
    mock_artifact_archive_handler_download,
    artifact_with_artifactory_url,
    base_artifact_handler,
    base_artifact_archive_handler,
    mock_astro_handler_get_user_allowed,
    mock_tfe_handler_create_run,
    mock_tfe_handler_get_workspace,
    mock_background_tasks_add_task,
    mock_push_archive,
    headers,
    client,
):
    artifact_id = artifact_with_artifactory_url.artifact_id
    stage = artifact_with_artifactory_url.stage.value
    response = client.post(
        f"/projects/plan/artifact/{artifact_id}/runs/{stage}",
        headers=headers,
    )
    assert response.status_code == status.HTTP_201_CREATED
    mock_rename_archive_tfvars_file.assert_called_once()
    mock_artifact_archive_handler_download.assert_called_once()
    mock_astro_handler_get_user_allowed.assert_called_once()
    mock_tfe_handler_create_run.assert_called_once()
    mock_tfe_handler_get_workspace.assert_called_once()
    mock_background_tasks_add_task.assert_called_once()
    data = response.json()
    run = RunRead(**data)
    assert isinstance(run, RunRead)
