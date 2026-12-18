"""
Module of TerraformConnector related fixtures
"""

from typing import List

from pytest import fixture

from ei.cmpe.cmpe_api.lib import TerraformConnector
from ei.cmpe.cmpe_api.lib.terraform.schemas import (
    Account,
    ConfigurationVersion,
    ConfigurationVersionCreated,
    Organization,
    Project,
    Provider,
    Response,
    Run,
    WorkspaceOutput,
    WorkspaceVariable,
)


@fixture
def terraform_connector(faker) -> TerraformConnector:
    yield TerraformConnector(url=faker.url())


@fixture
def mock_tfe_connector_apply_run(mocker):
    func = mocker.patch("ei.cmpe.cmpe_api.lib.terraform.TerraformConnector.apply_run")
    yield func


@fixture
def mock_tfe_connector_cancel_run(mocker):
    func = mocker.patch("ei.cmpe.cmpe_api.lib.terraform.TerraformConnector.cancel_run")
    yield func


@fixture
def mock_tfe_connector_create_destroy_run(mocker, tfe_run_details_json):
    func = mocker.patch(
        "ei.cmpe.cmpe_api.lib.terraform.TerraformConnector.create_destroy_run",
        return_value=Run.model_validate(tfe_run_details_json.get("data")),
    )
    yield func


@fixture
def mock_tfe_connector_create_configuration_version(mocker, tfe_configuration_version_json):
    func = mocker.patch(
        "ei.cmpe.cmpe_api.lib.terraform.TerraformConnector.create_configuration_version",
        return_value=ConfigurationVersionCreated.model_validate(tfe_configuration_version_json.get("data")),
    )
    yield func


@fixture
def mock_tfe_connector_create_project(mocker, tfe_project_json):
    func = mocker.patch(
        "ei.cmpe.cmpe_api.lib.terraform.TerraformConnector.create_project",
        return_value=Project.model_validate(tfe_project_json.get("data")),
    )
    yield func


@fixture
def mock_tfe_connector_create_run(mocker, tfe_run_details_json):
    func = mocker.patch(
        "ei.cmpe.cmpe_api.lib.terraform.TerraformConnector.create_run",
        return_value=Run.model_validate(tfe_run_details_json.get("data")),
    )
    yield func


@fixture
def mock_tfe_connector_create_workspace(mocker, tfe_workspace_json):
    func = mocker.patch(
        "ei.cmpe.cmpe_api.lib.terraform.TerraformConnector.create_workspace",
        return_value=WorkspaceOutput.model_validate(tfe_workspace_json.get("data")),
    )
    yield func


@fixture
def mock_tfe_connector_create_workspace_variable(mocker, tfe_workspace_variable_json):
    func = mocker.patch(
        "ei.cmpe.cmpe_api.lib.terraform.TerraformConnector.create_workspace_variable",
        return_value=WorkspaceVariable.model_validate(tfe_workspace_variable_json.get("data")),
    )
    yield func


@fixture
def mock_tfe_connector_delete_project(mocker):
    func = mocker.patch("ei.cmpe.cmpe_api.lib.terraform.TerraformConnector.delete_project")
    yield func


@fixture
def mock_tfe_connector_delete_workspace_variable(mocker):
    func = mocker.patch("ei.cmpe.cmpe_api.lib.terraform.TerraformConnector.delete_workspace_variable")
    yield func


@fixture
def mock_tfe_connector_get_account_details(mocker, tfe_account_json):
    func = mocker.patch(
        "ei.cmpe.cmpe_api.lib.terraform.TerraformConnector.get_account_details",
        return_value=Account.model_validate(tfe_account_json.get("data")),
    )
    yield func


@fixture
def mock_tfe_connector_get_configuration_version(mocker, tfe_configuration_version_json):
    func = mocker.patch(
        "ei.cmpe.cmpe_api.lib.terraform.TerraformConnector.get_configuration_version",
        return_value=ConfigurationVersion.model_validate(tfe_configuration_version_json.get("data")),
    )
    yield func


@fixture
def mock_tfe_connector_get_organization(mocker, tfe_organization_json):
    func = mocker.patch(
        "ei.cmpe.cmpe_api.lib.terraform.TerraformConnector.get_organization",
        return_value=Organization.model_validate(tfe_organization_json.get("data")),
    )
    yield func


@fixture
def mock_tfe_connector_get_project(mocker, tfe_project_json):
    func = mocker.patch(
        "ei.cmpe.cmpe_api.lib.terraform.TerraformConnector.get_project",
        return_value=Project.model_validate(tfe_project_json.get("data")),
    )
    yield func


@fixture
def mock_tfe_connector_get_run_details(mocker, tfe_run_details_json):
    func = mocker.patch(
        "ei.cmpe.cmpe_api.lib.terraform.TerraformConnector.get_run_details",
        return_value=Run.model_validate(tfe_run_details_json.get("data")),
    )
    yield func


@fixture
def mock_tfe_connector_get_workspace_lock_status(mocker, faker):
    func = mocker.patch(
        "ei.cmpe.cmpe_api.lib.terraform.TerraformConnector.get_workspace_lock_status", return_value=faker.boolean()
    )
    yield func


@fixture
def mock_tfe_connector_list_configuration_versions(mocker, tfe_configuration_versions_json):
    func = mocker.patch(
        "ei.cmpe.cmpe_api.lib.terraform.TerraformConnector.list_configuration_versions",
        return_value=Response[List[ConfigurationVersion]].model_validate(tfe_configuration_versions_json),
    )
    yield func


@fixture
def mock_tfe_connector_list_organizations(mocker, tfe_organizations_json):
    func = mocker.patch(
        "ei.cmpe.cmpe_api.lib.terraform.TerraformConnector.list_organizations",
        return_value=Response[List[Organization]].model_validate(tfe_organizations_json),
    )
    yield func


@fixture
def mock_tfe_connector_list_projects(mocker, tfe_projects_json):
    func = mocker.patch(
        "ei.cmpe.cmpe_api.lib.terraform.TerraformConnector.list_projects",
        return_value=Response[List[Project]].model_validate(tfe_projects_json),
    )
    yield func


@fixture
def mock_tfe_connector_list_registry_providers(mocker, tfe_providers_json):
    func = mocker.patch(
        "ei.cmpe.cmpe_api.lib.terraform.TerraformConnector.list_registry_providers",
        return_value=Response[List[Provider]].model_validate(tfe_providers_json),
    )
    yield func


@fixture
def mock_tfe_connector_list_runs(mocker, tfe_runs_json):
    func = mocker.patch(
        "ei.cmpe.cmpe_api.lib.terraform.TerraformConnector.list_runs",
        return_value=Response[List[Run]].model_validate(tfe_runs_json),
    )
    yield func


@fixture
def mock_tfe_connector_list_workspaces(mocker, tfe_workspaces_json):
    func = mocker.patch(
        "ei.cmpe.cmpe_api.lib.terraform.TerraformConnector.list_workspaces",
        return_value=Response[List[WorkspaceOutput]].model_validate(tfe_workspaces_json),
    )
    yield func


@fixture
def mock_tfe_connector_list_workspace_variables(
    mocker,
    faker,
    tfe_workspace_variables_json,
):
    func = mocker.patch(
        "ei.cmpe.cmpe_api.lib.terraform.TerraformConnector.list_workspace_variables",
        return_value=Response[List[WorkspaceVariable]].model_validate(tfe_workspace_variables_json),
    )
    yield func


@fixture
def mock_tfe_connector_show_workspace(mocker, faker, tfe_workspace_json):
    func = mocker.patch(
        "ei.cmpe.cmpe_api.lib.terraform.TerraformConnector.show_workspace",
        return_value=WorkspaceOutput.model_validate(tfe_workspace_json.get("data")),
    )
    yield func


@fixture
def mock_tfe_connector_update_project(mocker, tfe_project_json):
    func = mocker.patch(
        "ei.cmpe.cmpe_api.lib.terraform.TerraformConnector.update_project",
        return_value=Project.model_validate(tfe_project_json.get("data")),
    )
    yield func


@fixture
def mock_tfe_connector_update_workspace(mocker, tfe_workspace_json):
    func = mocker.patch(
        "ei.cmpe.cmpe_api.lib.terraform.TerraformConnector.update_workspace",
        return_value=WorkspaceOutput.model_validate(tfe_workspace_json.get("data")),
    )
    yield func


@fixture
def mock_tfe_connector_update_workspace_variable(mocker, tfe_workspace_variable_json):
    func = mocker.patch(
        "ei.cmpe.cmpe_api.lib.terraform.TerraformConnector.update_workspace_variable",
        return_value=WorkspaceVariable.model_validate(tfe_workspace_variable_json.get("data")),
    )
    yield func


@fixture
def mock_tfe_connector_upload_configuration_file(mocker):
    func = mocker.patch("ei.cmpe.cmpe_api.lib.terraform.TerraformConnector.upload_configuration_file")
    yield func


@fixture
def mock_tfe_connector_wait_configuration_version_ready(mocker, tfe_configuration_version_json):
    func = mocker.patch(
        "ei.cmpe.cmpe_api.lib.terraform.TerraformConnector.wait_configuration_version_ready",
        return_value=ConfigurationVersion.model_validate(tfe_configuration_version_json.get("data")),
    )
    yield func
