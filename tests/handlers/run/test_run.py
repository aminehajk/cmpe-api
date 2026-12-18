"""
Module for RunHandler tests
"""

from unittest.mock import Mock

from fastapi import HTTPException
from pytest import fail, raises

from ei.cmpe.cmpe_api.lib.terraform.schemas.run import RunStatus


class TestRunHandler:
    def test_apply_destroy_run(
        self, mock_tfe_handler_apply_run, mock_tfe_handler_get_run, mock_time_sleep, faker, run_in_db, run_handler
    ):
        run_id = faker.word()

        run_handler.apply_destroy_run(run_id=run_id, run=run_in_db)

        mock_tfe_handler_apply_run.assert_called_with(run_id=run_id)
        assert run_in_db.status == mock_tfe_handler_get_run.return_value.status.value

    def test_apply_run(
        self, mock_tfe_handler_apply_run, mock_tfe_handler_get_run, mock_time_sleep, faker, user, run_in_db, run_handler
    ):
        mock_run = Mock()
        mock_run.status = RunStatus.APPLYING
        mock_tfe_handler_get_run.return_value = mock_run

        run_id = faker.word()

        run = run_handler.apply_run(run_id=run_id, run=run_in_db)

        assert run
        assert run.status == mock_run.status.value
        mock_tfe_handler_apply_run.assert_called_with(run_id=run_id)

    def test_delete(
        self,
        mock_tfe_handler_create_destroy_run,
        mock_tfe_handler_get_workspace,
        mock_time_sleep,
        background_tasks,
        faker,
        user,
        run_in_db,
        run_handler,
    ):
        # Update mock functions return value in order only have necessary data
        mock_tfe_handler_create_destroy_run.return_value.attributes.status = RunStatus.POLICY_CHECKED

        mock_workspace = Mock()
        mock_workspace.locked = False
        mock_workspace.id = faker.word()
        mock_workspace.attributes.name = faker.word()
        mock_tfe_handler_get_workspace.return_value = mock_workspace

        try:
            run_handler.delete(run_id=run_in_db.id, user=user, background_tasks=background_tasks)
        except Exception as e:
            fail(f"Unexpected exception : {e}")
        mock_tfe_handler_get_workspace.assert_called_once()
        mock_tfe_handler_create_destroy_run.assert_called_once()

    def test_deploy(
        self,
        faker,
        mock_can_deploy_to_prod,
        mock_artifact_archive_handler_download,
        mock_rename_archive_tfvars_file,
        mock_background_tasks_add_task,
        mock_tfe_handler_create_run,
        mock_tfe_handler_get_workspace,
        background_tasks,
        artifact_with_artifactory_url,
        mock_push_archive,
        run_handler,
        user,
    ):
        artifact_id = artifact_with_artifactory_url.artifact_id
        stage = artifact_with_artifactory_url.stage
        run = run_handler.deploy(artifact_id=artifact_id, stage=stage, user=user, background_tasks=background_tasks)
        assert run
        mock_artifact_archive_handler_download.assert_called_once()
        mock_tfe_handler_create_run.assert_called_once()
        mock_tfe_handler_get_workspace.assert_called_once()
        mock_rename_archive_tfvars_file.assert_called_once()
        mock_background_tasks_add_task.assert_called_once()

    def test_deploy_workspace_not_found(
        self,
        faker,
        mock_can_deploy_to_prod,
        mock_artifact_archive_handler_download,
        mock_rename_archive_tfvars_file,
        mock_background_tasks_add_task,
        mock_tfe_handler_create_run,
        mock_tfe_handler_get_workspace,
        mock_tfe_handler_get_project_from_name,
        mock_tfe_handler_create_workspace,
        background_tasks,
        artifact_with_artifactory_url,
        mock_push_archive,
        run_handler,
        user,
    ):
        mock_tfe_handler_get_workspace.return_value = None

        artifact_id = artifact_with_artifactory_url.artifact_id
        stage = artifact_with_artifactory_url.stage
        run = run_handler.deploy(artifact_id=artifact_id, stage=stage, user=user, background_tasks=background_tasks)
        assert run
        mock_artifact_archive_handler_download.assert_called_once()
        mock_tfe_handler_get_workspace.assert_called_once()
        mock_tfe_handler_get_project_from_name.assert_called_once()
        mock_tfe_handler_create_workspace.assert_called_once()
        mock_tfe_handler_create_run.assert_called_once()
        mock_rename_archive_tfvars_file.assert_called_once()
        mock_background_tasks_add_task.assert_called_once()

    def test_get_run(self, run_in_db, user, run_handler):
        deployment_run = run_handler.get_run(user=user, run_id=run_in_db.id)
        assert deployment_run == run_in_db

    def test_get_run_not_found(self, faker, user, run_handler):
        run_id = faker.random_int()
        with raises(HTTPException):
            run_handler.get_run(user=user, run_id=run_id)
