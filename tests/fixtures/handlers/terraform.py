"""
Module of TerraformHandler related fixtures
"""

from pytest import fixture

from ei.cmpe.cmpe_api.handlers.terraform import TerraformHandler


@fixture
def terraform_handler(faker) -> TerraformHandler:
    url = faker.url()
    yield TerraformHandler(url=url)


@fixture
def mock_tfe_handler_add_workspace_variables(mocker):
    func = mocker.patch("ei.cmpe.cmpe_api.handlers.terraform.TerraformHandler.add_workspace_variables")
    yield func


@fixture
def mock_tfe_handler_apply_run(mocker):
    func = mocker.patch("ei.cmpe.cmpe_api.handlers.terraform.TerraformHandler.apply_run")
    yield func


@fixture
def mock_tfe_handler_cancel_run(mocker):
    func = mocker.patch("ei.cmpe.cmpe_api.handlers.terraform.TerraformHandler.cancel_run")
    yield func


@fixture
def mock_tfe_handler_clear_workspace_variables(mocker):
    func = mocker.patch("ei.cmpe.cmpe_api.handlers.terraform.TerraformHandler.clear_workspace_variables")
    yield func


@fixture
def mock_tfe_handler_create_destroy_run(mocker, mock_tfe_connector_create_destroy_run):
    func = mocker.patch(
        "ei.cmpe.cmpe_api.handlers.terraform.TerraformHandler.create_destroy_run",
        return_value=mock_tfe_connector_create_destroy_run(),
    )
    yield func


@fixture
def mock_tfe_handler_create_project(mocker, mock_tfe_connector_create_project):
    func = mocker.patch(
        "ei.cmpe.cmpe_api.handlers.terraform.TerraformHandler.create_project",
        return_value=mock_tfe_connector_create_project(),
    )
    yield func


@fixture
def mock_tfe_handler_create_workspace(mocker, mock_tfe_connector_create_workspace):
    func = mocker.patch(
        "ei.cmpe.cmpe_api.handlers.terraform.TerraformHandler.create_workspace",
        return_value=mock_tfe_connector_create_workspace(),
    )
    yield func


@fixture
def mock_tfe_handler_create_workspace_variable(mocker, mock_tfe_connector_create_workspace_variable):
    func = mocker.patch(
        "ei.cmpe.cmpe_api.handlers.terraform.TerraformHandler.create_workspace_variable",
        return_value=mock_tfe_connector_create_workspace_variable(),
    )
    yield func


@fixture
def mock_tfe_handler_delete_project(mocker):
    func = mocker.patch("ei.cmpe.cmpe_api.handlers.terraform.TerraformHandler.delete_project")
    yield func


@fixture
def mock_tfe_handler_create_run(mocker, mock_tfe_connector_create_run):
    func = mocker.patch(
        "ei.cmpe.cmpe_api.handlers.TerraformHandler.create_run", return_value=mock_tfe_connector_create_run()
    )
    yield func


@fixture
def mock_tfe_handler_delete_workspace_variable(mocker):
    func = mocker.patch("ei.cmpe.cmpe_api.handlers.terraform.TerraformHandler.delete_workspace_variable")
    yield func


@fixture
def mock_tfe_handler_get_configuration_version(mocker, mock_tfe_connector_get_configuration_version):
    func = mocker.patch(
        "ei.cmpe.cmpe_api.handlers.terraform.TerraformHandler.get_configuration_version",
        return_value=mock_tfe_connector_get_configuration_version(),
    )
    yield func


@fixture
def mock_tfe_handler_get_organization(mocker, mock_tfe_connector_get_organization):
    func = mocker.patch(
        "ei.cmpe.cmpe_api.handlers.terraform.TerraformHandler.get_organization",
        return_value=mock_tfe_connector_get_organization(),
    )
    yield func


@fixture
def mock_tfe_handler_get_project(mocker, mock_tfe_connector_get_project):
    func = mocker.patch(
        "ei.cmpe.cmpe_api.handlers.terraform.TerraformHandler.get_project",
        return_value=mock_tfe_connector_get_project(),
    )
    yield func


@fixture
def mock_tfe_handler_get_project_from_name(mocker, mock_tfe_connector_get_project):
    func = mocker.patch(
        "ei.cmpe.cmpe_api.handlers.terraform.TerraformHandler.get_project_from_name",
        return_value=mock_tfe_connector_get_project(),
    )
    yield func


@fixture
def mock_tfe_handler_get_run(mocker, mock_tfe_connector_get_run_details):
    func = mocker.patch(
        "ei.cmpe.cmpe_api.handlers.terraform.TerraformHandler.get_run",
        return_value=mock_tfe_connector_get_run_details(),
    )
    yield func


@fixture
def mock_tfe_handler_get_workspace(mocker, mock_tfe_connector_show_workspace):
    func = mocker.patch(
        "ei.cmpe.cmpe_api.handlers.terraform.TerraformHandler.get_workspace",
        return_value=mock_tfe_connector_show_workspace(),
    )
    yield func


@fixture
def mock_tfe_handler_get_workspace_from_id(mocker, mock_tfe_connector_show_workspace):
    func = mocker.patch(
        "ei.cmpe.cmpe_api.handlers.terraform.TerraformHandler.get_workspace_from_id",
        return_value=mock_tfe_connector_show_workspace(),
    )
    yield func


@fixture
def mock_tfe_handler_list_configuration_versions(mocker, mock_tfe_connector_list_configuration_versions):
    func = mocker.patch(
        "ei.cmpe.cmpe_api.handlers.terraform.TerraformHandler.list_configuration_versions",
        return_value=mock_tfe_connector_list_configuration_versions(),
    )
    yield func


@fixture
def mock_tfe_handler_list_organizations(mocker, mock_tfe_connector_list_organizations):
    func = mocker.patch(
        "ei.cmpe.cmpe_api.handlers.terraform.TerraformHandler.list_organizations",
        return_value=mock_tfe_connector_list_organizations(),
    )
    yield func


@fixture
def mock_tfe_handler_list_projects(mocker, mock_tfe_connector_list_projects):
    func = mocker.patch(
        "ei.cmpe.cmpe_api.handlers.terraform.TerraformHandler.list_projects",
        return_value=mock_tfe_connector_list_projects(),
    )
    yield func


@fixture
def mock_tfe_handler_list_registry_providers(mocker, mock_tfe_connector_list_registry_providers):
    func = mocker.patch(
        "ei.cmpe.cmpe_api.handlers.terraform.TerraformHandler.list_registry_providers",
        return_value=mock_tfe_connector_list_registry_providers(),
    )
    yield func


@fixture
def mock_tfe_handler_list_runs(mocker, mock_tfe_connector_list_runs):
    func = mocker.patch(
        "ei.cmpe.cmpe_api.handlers.terraform.TerraformHandler.list_runs", return_value=mock_tfe_connector_list_runs()
    )
    yield func


@fixture
def mock_tfe_handler_list_workspaces(mocker, mock_tfe_connector_list_workspaces):
    func = mocker.patch(
        "ei.cmpe.cmpe_api.handlers.terraform.TerraformHandler.list_workspaces",
        return_value=mock_tfe_connector_list_workspaces(),
    )
    yield func


@fixture
def mock_tfe_handler_list_workspace_variables(mocker, mock_tfe_connector_list_workspace_variables):
    func = mocker.patch(
        "ei.cmpe.cmpe_api.handlers.terraform.TerraformHandler.list_workspace_variables",
        return_value=mock_tfe_connector_list_workspace_variables().data,
    )
    yield func


@fixture
def mock_tfe_handler_update_project(mocker, mock_tfe_connector_update_project):
    func = mocker.patch(
        "ei.cmpe.cmpe_api.handlers.terraform.TerraformHandler.update_project",
        return_value=mock_tfe_connector_update_project(),
    )
    yield func


@fixture
def mock_tfe_handler_update_workspace(mocker, mock_tfe_connector_update_workspace):
    func = mocker.patch(
        "ei.cmpe.cmpe_api.handlers.terraform.TerraformHandler.update_workspace",
        return_value=mock_tfe_connector_update_workspace(),
    )
    yield func


@fixture
def mock_tfe_handler_update_workspace_from_id(mocker, mock_tfe_connector_update_workspace):
    func = mocker.patch(
        "ei.cmpe.cmpe_api.handlers.terraform.TerraformHandler.update_workspace_from_id",
        return_value=mock_tfe_connector_update_workspace(),
    )
    yield func


@fixture
def mock_tfe_handler_update_workspace_variable(mocker, mock_tfe_connector_update_workspace_variable):
    func = mocker.patch(
        "ei.cmpe.cmpe_api.handlers.terraform.TerraformHandler.update_workspace_variable",
        return_value=mock_tfe_connector_update_workspace_variable(),
    )
    yield func
