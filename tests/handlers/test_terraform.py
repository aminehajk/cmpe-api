"""
Test module of TerraformHandler
"""

from ei.cmpe.cmpe_api.handlers.terraform import TerraformHandler
from ei.cmpe.cmpe_api.lib.terraform.schemas import (
    ProjectAttributesCommon,
    ProjectAttributesInput,
    Run,
    WorkspaceAttributesInput,
    WorkspaceOutput,
)
from ei.cmpe.cmpe_api.schemas import WorkspaceVariableAttributesCreate, WorkspaceVariableAttributesUpdate


class TestTFEHandler:
    def test_init(self, faker):
        url = faker.uri()

        terraform_handler = TerraformHandler(url=url)

        assert terraform_handler.tfe_connector is not None
        assert terraform_handler.tfe_connector.root_url == url

    def test_add_workspace_variables(
        self,
        mock_tfe_connector_create_workspace_variable,
        mock_tfe_connector_list_workspace_variables,
        mock_tfe_handler_clear_workspace_variables,
        faker,
        service_template,
        service_request,
        terraform_handler,
    ):
        terraform_handler.add_workspace_variables(faker.word(), service_template, service_request)
        mock_tfe_connector_list_workspace_variables.assert_called_once()
        mock_tfe_handler_clear_workspace_variables.assert_called_once()
        assert mock_tfe_connector_create_workspace_variable.call_count > 0

    def test_apply_run(self, mock_tfe_connector_apply_run, faker, terraform_handler):
        run_id = faker.word()
        comment = faker.sentence()
        terraform_handler.apply_run(run_id=run_id, comment=comment)
        mock_tfe_connector_apply_run.assert_called_with(run_id=run_id, comment=comment)

    def test_cancel_run(self, mock_tfe_connector_cancel_run, faker, terraform_handler):
        run_id = faker.word()
        comment = faker.sentence()
        terraform_handler.cancel_run(run_id=run_id, comment=comment)
        mock_tfe_connector_cancel_run.assert_called_with(run_id=run_id, comment=comment)

    def test_clear_workspace_variables(
        self,
        mock_tfe_connector_delete_workspace_variable,
        mock_tfe_handler_list_workspace_variables,
        faker,
        terraform_handler,
    ):
        workspace_id = faker.word()

        terraform_handler.clear_workspace_variables(workspace_id)
        mock_tfe_handler_list_workspace_variables.assert_called_once()
        mock_tfe_handler_list_workspace_variables.assert_called_with(workspace_id=workspace_id)
        mock_tfe_connector_delete_workspace_variable.assert_called_once()

    def test_create_destroy_run(self, mock_tfe_connector_create_destroy_run, faker, terraform_handler):
        run = terraform_handler.create_destroy_run(faker.word())
        mock_tfe_connector_create_destroy_run.assert_called_once()
        assert run == Run.model_validate(mock_tfe_connector_create_destroy_run())

    def test_create_project(self, mock_tfe_connector_create_project, faker, terraform_handler):
        organization_name = faker.word()
        name = faker.word()
        # Ensure it satisfies ProjectAttributesCommon(min_length=3)
        while len(name) < 3:
            name = faker.word()
        description = faker.sentence()

        _ = terraform_handler.create_project(
            organization_name=organization_name, payload=ProjectAttributesCommon(name=name, description=description)
        )
        mock_tfe_connector_create_project.assert_called_once()

    def test_create_run(
        self,
        mock_tfe_connector_create_configuration_version,
        mock_tfe_connector_upload_configuration_file,
        mock_tfe_connector_wait_configuration_version_ready,
        mock_tfe_connector_create_run,
        faker,
        terraform_handler,
    ):

        file_path = faker.file_path(extension="tar.gz")

        run = terraform_handler.create_run(workspace_id=faker.word(), archive_path=file_path)
        mock_tfe_connector_create_configuration_version.assert_called_once()
        mock_tfe_connector_upload_configuration_file.assert_called_once()
        mock_tfe_connector_wait_configuration_version_ready.assert_called_once()
        mock_tfe_connector_create_run.assert_called_once()
        assert run == Run.model_validate(mock_tfe_connector_create_run())

    def test_create_workspace(self, mock_tfe_connector_create_workspace, faker, terraform_handler):
        organization_name = faker.word()
        tfe_project_id = faker.word()

        payload = WorkspaceAttributesInput(name=faker.word(), description=faker.sentence())

        workspace = terraform_handler.create_workspace(
            organization_name=organization_name, tfe_project_id=tfe_project_id, payload=payload
        )
        mock_tfe_connector_create_workspace.assert_called_with(
            organization_name=organization_name, tfe_project_id=tfe_project_id, payload=payload
        )
        assert workspace == WorkspaceOutput.model_validate(mock_tfe_connector_create_workspace())

    def test_create_workspace_variable(self, mock_tfe_connector_create_workspace_variable, faker, terraform_handler):
        workspace_id = faker.word()
        service = faker.word()
        name = faker.word()
        description = faker.sentence()
        hcl = faker.boolean()
        sensitive = faker.boolean()
        value = faker.word()

        _ = terraform_handler.create_workspace_variable(
            workspace_id=workspace_id,
            workspace_variable=WorkspaceVariableAttributesCreate(
                service=service, name=name, description=description, hcl=hcl, sensitive=sensitive, value=value
            ),
        )
        mock_tfe_connector_create_workspace_variable.assert_called_once()

    def test_delete_project(self, mock_tfe_connector_delete_project, faker, terraform_handler):
        project_id = faker.word()

        terraform_handler.delete_project(project_id)
        mock_tfe_connector_delete_project.assert_called_once()

    def test_delete_workspace_variable(self, mock_tfe_connector_delete_workspace_variable, faker, terraform_handler):
        workspace_id = faker.word()
        variable_id = faker.word()

        terraform_handler.delete_workspace_variable(workspace_id=workspace_id, variable_id=variable_id)
        mock_tfe_connector_delete_workspace_variable.assert_called_once()

    def test_get_configuration_version(
        self, faker, mock_tfe_connector_get_configuration_version, tfe_configuration_version_json, terraform_handler
    ):
        organization = terraform_handler.get_configuration_version(faker.word())
        mock_tfe_connector_get_configuration_version.assert_called_once()
        assert organization.id == tfe_configuration_version_json["data"]["id"]

    def test_get_organization(
        self, faker, mock_tfe_connector_get_organization, tfe_organization_json, terraform_handler
    ):
        organization = terraform_handler.get_organization(faker.word())
        mock_tfe_connector_get_organization.assert_called_once()
        assert organization.id == tfe_organization_json["data"]["id"]
        assert organization.type == "organizations"

    def test_get_project(self, faker, mock_tfe_connector_get_project, tfe_project_json, terraform_handler):
        project = terraform_handler.get_project(faker.word())
        mock_tfe_connector_get_project.assert_called_once()
        assert project.id == tfe_project_json["data"]["id"]
        assert project.type == "projects"

    def test_get_run(self, mock_tfe_connector_get_run_details, faker, terraform_handler):
        run_id = faker.word()
        _ = terraform_handler.get_run(run_id)
        mock_tfe_connector_get_run_details.assert_called_once()

    def test_get_status(self, mock_tfe_connector_get_account_details, terraform_handler):
        assert terraform_handler.get_status()

    def test_get_workspace(self, mock_tfe_connector_show_workspace, faker, terraform_handler):
        organization_name = faker.word()
        workspace_name = faker.word()

        _ = terraform_handler.get_workspace(organization_name=organization_name, workspace_name=workspace_name)
        mock_tfe_connector_show_workspace.assert_called_once()
        mock_tfe_connector_show_workspace.assert_called_with(
            organization_name=organization_name, workspace_name=workspace_name
        )

    def test_get_workspace_from_id(self, mock_tfe_connector_show_workspace, faker, terraform_handler):
        workspace_id = faker.word()

        _ = terraform_handler.get_workspace_from_id(workspace_id)
        mock_tfe_connector_show_workspace.assert_called_once()
        mock_tfe_connector_show_workspace.assert_called_with(workspace_id=workspace_id)

    def test_list_configuration_versions(
        self, faker, mock_tfe_connector_list_configuration_versions, terraform_handler, pagination_parameters
    ):
        terraform_response = terraform_handler.list_configuration_versions(faker.word(), pagination_parameters)
        mock_tfe_connector_list_configuration_versions.assert_called_once()
        assert len(terraform_response.data) > 0

    def test_list_organizations(
        self, faker, mock_tfe_connector_list_organizations, terraform_handler, pagination_parameters
    ):
        terraform_response = terraform_handler.list_organizations(pagination_parameters=pagination_parameters)
        mock_tfe_connector_list_organizations.assert_called_once()
        assert len(terraform_response.data) > 0
        assert terraform_response.metadata
        assert terraform_response.links

    def test_list_projects(self, faker, mock_tfe_connector_list_projects, terraform_handler, pagination_parameters):
        terraform_response = terraform_handler.list_projects(faker.word(), pagination_parameters=pagination_parameters)
        mock_tfe_connector_list_projects.assert_called_once()
        assert len(terraform_response.data) > 0
        assert terraform_response.metadata
        assert terraform_response.links

    def test_list_registry_providers(
        self, faker, mock_tfe_connector_list_registry_providers, terraform_handler, pagination_parameters
    ):
        terraform_response = terraform_handler.list_registry_providers(
            faker.word(), pagination_parameters=pagination_parameters
        )
        mock_tfe_connector_list_registry_providers.assert_called_once()
        assert len(terraform_response.data) > 0

    def test_list_runs(self, faker, mock_tfe_connector_list_runs, terraform_handler, pagination_parameters):
        terraform_response = terraform_handler.list_runs(faker.word(), pagination_parameters)
        mock_tfe_connector_list_runs.assert_called_once()
        assert len(terraform_response.data) > 0

    def test_list_workspace_variables(self, mock_tfe_connector_list_workspace_variables, faker, terraform_handler):
        workspace_variables = terraform_handler.list_workspace_variables(faker.word())
        mock_tfe_connector_list_workspace_variables.assert_called_once()
        assert len(workspace_variables) > 0

    def test_list_workspaces(self, faker, mock_tfe_connector_list_workspaces, terraform_handler, pagination_parameters):
        terraform_response = terraform_handler.list_workspaces(
            faker.word(), pagination_parameters=pagination_parameters
        )
        mock_tfe_connector_list_workspaces.assert_called_once()
        assert len(terraform_response.data) > 0

    def test_update_project(self, mock_tfe_connector_update_project, faker, terraform_handler):
        project_id = faker.word()
        name = faker.pystr(min_chars=3)
        description = faker.sentence()

        _ = terraform_handler.update_project(
            project_id=project_id, payload=ProjectAttributesInput(name=name, description=description)
        )
        mock_tfe_connector_update_project.assert_called_once()

    def test_update_workspace(self, mock_tfe_connector_update_workspace, faker, terraform_handler):
        organization_name = faker.word()
        workspace_name = faker.word()
        name = faker.pystr(min_chars=3)
        description = faker.sentence()

        _ = terraform_handler.update_workspace(
            organization_name=organization_name,
            workspace_name=workspace_name,
            payload=WorkspaceAttributesInput(description=description, name=name),
        )
        mock_tfe_connector_update_workspace.assert_called_once()

    def test_update_workspace_from_id(self, mock_tfe_connector_update_workspace, faker, terraform_handler):
        workspace_id = faker.word()
        name = faker.pystr(min_chars=3)
        description = faker.sentence()

        _ = terraform_handler.update_workspace_from_id(
            workspace_id=workspace_id, payload=WorkspaceAttributesInput(description=description, name=name)
        )
        mock_tfe_connector_update_workspace.assert_called_once()

    def test_update_workspace_variable(self, mock_tfe_connector_update_workspace_variable, faker, terraform_handler):
        workspace_id = faker.word()
        variable_id = faker.word()
        description = faker.sentence()
        hcl = faker.boolean()
        sensitive = faker.boolean()
        value = faker.word()

        _ = terraform_handler.update_workspace_variable(
            workspace_id=workspace_id,
            variable_id=variable_id,
            payload=WorkspaceVariableAttributesUpdate(
                description=description, hcl=hcl, sensitive=sensitive, value=value
            ),
        )
        mock_tfe_connector_update_workspace_variable.assert_called_once()
