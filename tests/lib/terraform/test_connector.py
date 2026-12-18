"""
Test module of TerraformConnector
"""

from typing import List
from unittest.mock import Mock

from pytest import raises

from ei.cmpe.cmpe_api.exceptions import BadRequestConnectorException
from ei.cmpe.cmpe_api.lib.terraform import TerraformConnector
from ei.cmpe.cmpe_api.lib.terraform.schemas import (
    Account,
    ConfigurationVersion,
    ConfigurationVersionCreated,
    Organization,
    Project,
    ProjectAttributesCommon,
    ProjectAttributesInput,
    Provider,
    ProviderVersion,
    Response,
    Run,
    WorkspaceAttributesInput,
    WorkspaceOutput,
    WorkspaceVariable,
)
from ei.cmpe.cmpe_api.lib.terraform.static import *
from ei.cmpe.cmpe_api.schemas import WorkspaceVariableAttributesCreate, WorkspaceVariableAttributesUpdate


class TestTerraformConnector:
    def test_init(self, faker):
        url = faker.url()
        terraform_connector = TerraformConnector(url=url)
        assert terraform_connector.root_url == url

    def test_headers(self, terraform_connector):
        headers = terraform_connector.headers

        assert "Content-Type" in headers
        assert headers["Content-Type"] == "application/vnd.api+json"

    def test_apply_run(self, mock_requests_post, faker, terraform_connector):
        run_id = faker.word()
        comment = faker.sentence()
        terraform_connector.apply_run(run_id=run_id, comment=comment)
        mock_requests_post.assert_called_with(
            url=terraform_connector.root_url + PROXY_URI_PATH_RUN_APPLY.format(run_id=run_id),
            data=None,
            json={"comment": comment},
            files=None,
            headers=terraform_connector.headers,
        )

    def test_build_pagination_params_page_number(self, faker):
        page_number = faker.random_int()
        initial_params = faker.pydict(nb_elements=faker.random_int(0, 5))
        initial_size = len(initial_params)

        params = TerraformConnector._build_pagination_params(params=initial_params, page_number=page_number)
        assert len(params) == 1 + initial_size
        assert not params.get("page[size]")
        assert params.get("page[number]") == page_number

    def test_build_pagination_params_page_size(self, faker):
        page_size = faker.random_int()
        initial_params = faker.pydict(nb_elements=faker.random_int(0, 5))
        initial_size = len(initial_params)

        params = TerraformConnector._build_pagination_params(params=initial_params, page_size=page_size)
        assert len(params) == 1 + initial_size
        assert params.get("page[size]") == page_size
        assert not params.get("page[number]")

    def test_build_pagination_params(self, faker):
        page_number = faker.random_int()
        page_size = faker.random_int()
        initial_params = faker.pydict(nb_elements=faker.random_int(0, 5))
        initial_size = len(initial_params)

        params = TerraformConnector._build_pagination_params(
            params=initial_params, page_size=page_size, page_number=page_number
        )
        assert len(params) == 2 + initial_size
        assert params.get("page[size]") == page_size
        assert params.get("page[number]") == page_number

    def test_build_search_query_params_q(self, faker):
        q = faker.word()
        initial_params = faker.pydict(nb_elements=faker.random_int(0, 5))
        initial_size = len(initial_params)

        params = TerraformConnector._build_search_query_params(params=initial_params, q=q)
        assert len(params) == 1 + initial_size
        assert params.get("q") == q
        assert not params.get("q[email]")
        assert not params.get("q[name]")

    def test_build_search_query_params_q_email(self, faker):
        q_email = faker.email()
        initial_params = faker.pydict(nb_elements=faker.random_int(0, 5))
        initial_size = len(initial_params)

        params = TerraformConnector._build_search_query_params(params=initial_params, q_email=q_email)
        assert len(params) == 1 + initial_size
        assert not params.get("q")
        assert params.get("q[email]") == q_email
        assert not params.get("q[name]")

    def test_build_search_query_params_q_name(self, faker):
        q_name = faker.name()
        initial_params = faker.pydict(nb_elements=faker.random_int(0, 5))
        initial_size = len(initial_params)

        params = TerraformConnector._build_search_query_params(params=initial_params, q_name=q_name)
        assert len(params) == 1 + initial_size
        assert not params.get("q")
        assert not params.get("q[email]")
        assert params.get("q[name]") == q_name

    def test_build_search_query_params(self, faker):
        q = faker.word()
        q_email = faker.email()
        q_name = faker.name()
        initial_params = faker.pydict(nb_elements=faker.random_int(0, 5))
        initial_size = len(initial_params)

        params = TerraformConnector._build_search_query_params(
            params=initial_params, q=q, q_email=q_email, q_name=q_name
        )
        assert len(params) == 3 + initial_size
        assert params.get("q") == q
        assert params.get("q[email]") == q_email
        assert params.get("q[name]") == q_name

    def test_cancel_run(self, mock_requests_post, faker, terraform_connector):
        run_id = faker.word()
        comment = faker.sentence()
        terraform_connector.cancel_run(run_id=run_id, comment=comment)
        mock_requests_post.assert_called_with(
            url=terraform_connector.root_url + PROXY_URI_PATH_RUN_CANCEL.format(run_id=run_id),
            data=None,
            json={"comment": comment},
            files=None,
            headers=terraform_connector.headers,
        )

    def test_create_destroy_run(self, tfe_run_details_json, faker, mock_requests_post, terraform_connector):
        mock_response = Mock()
        mock_response.json.return_value = tfe_run_details_json
        mock_requests_post.return_value = mock_response

        workspace_id = faker.word()
        run = terraform_connector.create_destroy_run(workspace_id)

        mock_requests_post.assert_called_with(
            url=terraform_connector.root_url + PROXY_URI_PATH_RUN_DESTROY,
            json={"workspace_id": workspace_id},
            data=None,
            files=None,
            headers=terraform_connector.headers,
        )

        assert run == Run.model_validate(mock_requests_post().json().get("data"))
        assert run == Run.model_validate(tfe_run_details_json.get("data"))

    def test_create_configuration_version(
        self, faker, mock_requests_post, tfe_configuration_version_created_json, terraform_connector
    ):
        mock_response = Mock()
        mock_response.json.return_value = tfe_configuration_version_created_json
        mock_requests_post.return_value = mock_response

        workspace_id = faker.word()

        configuration_version = terraform_connector.create_configuration_version(workspace_id)
        mock_requests_post.assert_called_with(
            url=terraform_connector.root_url
            + PROXY_URI_PATH_WORKSPACE_CONFIGURATION_VERSIONS.format(workspace_id=workspace_id),
            data=None,
            json=None,
            files=None,
            headers=terraform_connector.headers,
        )
        assert configuration_version == ConfigurationVersionCreated.model_validate(
            mock_requests_post().json().get("data")
        )
        assert configuration_version == ConfigurationVersionCreated.model_validate(
            tfe_configuration_version_created_json.get("data")
        )

    def test_create_project(self, mock_requests_post, faker, tfe_project_json, terraform_connector):
        mock_response = Mock()
        mock_response.json.return_value = tfe_project_json
        mock_requests_post.return_value = mock_response

        organization_name = faker.word()
        # faker.word() peut générer des mots < 3 caractères (ex: "as", "be") :
        # utiliser pystr pour garantir min_length=3 (contrainte de ProjectAttributesCommon.name)
        name = faker.pystr(min_chars=3, max_chars=20)
        description = faker.sentence()

        payload = ProjectAttributesCommon(name=name, description=description)

        project = terraform_connector.create_project(organization_name=organization_name, payload=payload)
        mock_requests_post.assert_called_with(
            url=terraform_connector.root_url
            + PROXY_URI_PATH_ORGANIZATION_PROJECTS.format(organization_name=organization_name),
            json=payload.model_dump(exclude_none=True),
            data=None,
            files=None,
            headers=terraform_connector.headers,
        )
        assert project == Project.model_validate(mock_requests_post().json().get("data"))
        assert project == Project.model_validate(tfe_project_json.get("data"))

    def test_create_run(self, mock_requests_post, faker, tfe_run_details_json, terraform_connector):
        mock_response = Mock()
        mock_response.json.return_value = tfe_run_details_json
        mock_requests_post.return_value = mock_response

        workspace_id = faker.word()
        configuration_version_id = faker.word()

        run = terraform_connector.create_run(workspace_id, configuration_version_id)
        mock_requests_post.assert_called_with(
            url=terraform_connector.root_url + PROXY_URI_PATH_RUN_CREATE,
            json={"workspace_id": workspace_id, "configuration_version_id": configuration_version_id},
            data=None,
            files=None,
            headers=terraform_connector.headers,
        )
        assert run == Run.model_validate(mock_requests_post().json().get("data"))
        assert run == Run.model_validate(tfe_run_details_json.get("data"))

    def test_create_workspace(self, mock_requests_post, faker, tfe_workspace_json, terraform_connector):
        mock_response = Mock()
        mock_response.json.return_value = tfe_workspace_json
        mock_requests_post.return_value = mock_response

        organization_name = faker.word()
        tfe_project_id = faker.word()

        payload = WorkspaceAttributesInput(workspace_name=faker.word(), description=faker.sentence())

        workspace = terraform_connector.create_workspace(
            organization_name=organization_name, tfe_project_id=tfe_project_id, payload=payload
        )
        mock_requests_post.assert_called_with(
            url=terraform_connector.root_url
            + PROXY_URI_PATH_ORGANIZATION_WORKSPACES.format(organization_name=organization_name),
            data=None,
            json={"tfe_project_id": tfe_project_id, **payload.model_dump(exclude_none=True)},
            files=None,
            headers=terraform_connector.headers,
        )
        assert workspace == WorkspaceOutput.model_validate(mock_requests_post().json().get("data"))
        assert workspace == WorkspaceOutput.model_validate(tfe_workspace_json.get("data"))

    def test_create_workspace_variable(
        self,
        mock_requests_post,
        faker,
        tfe_workspace_variable_json,
        terraform_connector,
    ):
        mock_response = Mock()
        mock_response.json.return_value = tfe_workspace_variable_json
        mock_requests_post.return_value = mock_response

        workspace_id = faker.word()
        description = faker.sentence()
        category = faker.random_element(["terraform", "env"])
        hcl = faker.boolean()
        sensitive = faker.boolean()
        value = faker.word()
        service = faker.word()
        name = faker.word()
        payload = WorkspaceVariableAttributesCreate(
            service=service,
            name=name,
            description=description,
            category=category,
            hcl=hcl,
            sensitive=sensitive,
            value=value,
        )
        workspace_variable = terraform_connector.create_workspace_variable(
            workspace_id=workspace_id, workspace_variable=payload
        )

        mock_requests_post.assert_called_with(
            url=terraform_connector.root_url + PROXY_URI_PATH_WORKSPACE_VARIABLES.format(workspace_id=workspace_id),
            json=payload.model_dump(exclude_none=True),
            data=None,
            files=None,
            headers=terraform_connector.headers,
        )
        assert workspace_variable == WorkspaceVariable.model_validate(mock_requests_post().json().get("data"))
        assert workspace_variable == WorkspaceVariable.model_validate(tfe_workspace_variable_json.get("data"))

    def test_delete_project(self, mock_requests_delete, faker, terraform_connector):
        project_id = faker.word()

        terraform_connector.delete_project(project_id=project_id)
        mock_requests_delete.assert_called_with(
            url=terraform_connector.root_url + PROXY_URI_PATH_PROJECT.format(project_id=project_id),
            headers=terraform_connector.headers,
        )

    def test_delete_workspace_variable(self, mock_requests_delete, faker, terraform_connector):
        workspace_id = faker.word()
        variable_id = faker.word()

        terraform_connector.delete_workspace_variable(workspace_id=workspace_id, variable_id=variable_id)
        mock_requests_delete.assert_called_with(
            url=terraform_connector.root_url
            + PROXY_URI_PATH_WORKSPACE_VARIABLE.format(workspace_id=workspace_id, variable_id=variable_id),
            headers=terraform_connector.headers,
        )

    def test_get(self, mock_requests_get, faker, terraform_connector):
        url = faker.uri_path()
        params = faker.pydict(nb_elements=2)
        headers = faker.pydict(nb_elements=2)

        _ = terraform_connector.get(url=url, params=params, headers=headers)
        mock_requests_get.assert_called_with(
            url=terraform_connector.root_url + url, params=params, headers=headers, stream=None
        )

    def test_get_account_details(self, mock_requests_get, faker, terraform_connector, tfe_account_json):
        mock_response = Mock()
        mock_response.json.return_value = tfe_account_json
        mock_requests_get.return_value = mock_response

        account = terraform_connector.get_account_details()
        mock_requests_get.assert_called_with(
            url=terraform_connector.root_url + PROXY_URI_PATH_ACCOUNT_DETAILS,
            params=None,
            stream=None,
            headers=terraform_connector.headers,
        )
        assert account == Account.model_validate(mock_requests_get().json().get("data"))
        assert account == Account.model_validate(tfe_account_json.get("data"))

    def test_get_configuration_version(
        self, mock_requests_get, faker, terraform_connector, tfe_configuration_version_json
    ):
        mock_response = Mock()
        mock_response.json.return_value = tfe_configuration_version_json
        mock_requests_get.return_value = mock_response

        configuration_id = faker.word()

        configuration_version = terraform_connector.get_configuration_version(configuration_id)
        mock_requests_get.assert_called_with(
            url=terraform_connector.root_url
            + PROXY_URI_PATH_CONFIGURATION_VERSION.format(configuration_id=configuration_id),
            params=None,
            stream=None,
            headers=terraform_connector.headers,
        )
        assert configuration_version == ConfigurationVersion.model_validate(mock_requests_get().json().get("data"))
        assert configuration_version == ConfigurationVersion.model_validate(tfe_configuration_version_json.get("data"))

    def test_get_organization(self, mock_requests_get, faker, terraform_connector, tfe_organization_json):
        mock_response = Mock()
        mock_response.json.return_value = tfe_organization_json
        mock_requests_get.return_value = mock_response

        organization_name = faker.word()

        organization = terraform_connector.get_organization(organization_name)
        mock_requests_get.assert_called_with(
            url=terraform_connector.root_url + PROXY_URI_PATH_ORGANIZATION.format(organization_name=organization_name),
            params=None,
            stream=None,
            headers=terraform_connector.headers,
        )
        assert organization == Organization.model_validate(mock_requests_get().json().get("data"))
        assert organization == Organization.model_validate(tfe_organization_json.get("data"))

    def test_get_project(self, mock_requests_get, faker, terraform_connector, tfe_project_json):
        mock_response = Mock()
        mock_response.json.return_value = tfe_project_json
        mock_requests_get.return_value = mock_response

        project_id = faker.word()

        project = terraform_connector.get_project(project_id)

        mock_requests_get.assert_called_with(
            url=terraform_connector.root_url + PROXY_URI_PATH_PROJECT.format(project_id=project_id),
            params=None,
            stream=None,
            headers=terraform_connector.headers,
        )
        assert project == Project.model_validate(mock_requests_get().json().get("data"))
        assert project == Project.model_validate(tfe_project_json.get("data"))

    def test_get_run_details(self, mock_requests_get, faker, tfe_run_details_json, terraform_connector):
        mock_response = Mock()
        mock_response.json.return_value = tfe_run_details_json
        mock_requests_get.return_value = mock_response

        run_id = faker.word()

        run = terraform_connector.get_run_details(run_id=run_id)

        mock_requests_get.assert_called_with(
            url=terraform_connector.root_url + PROXY_URI_PATH_RUN.format(run_id=run_id),
            params=None,
            stream=None,
            headers=terraform_connector.headers,
        )
        assert run == Run.model_validate(mock_requests_get().json().get("data"))
        assert run == Run.model_validate(tfe_run_details_json.get("data"))

    def test_list_configuration_versions(
        self, mock_requests_get, faker, terraform_connector, tfe_configuration_versions_json, pagination_parameters
    ):
        mock_response = Mock()
        mock_response.json.return_value = tfe_configuration_versions_json
        mock_requests_get.return_value = mock_response

        workspace_id = faker.word()

        response_configuration_versions = terraform_connector.list_configuration_versions(
            workspace_id=workspace_id, pagination_parameters=pagination_parameters
        )
        mock_requests_get.assert_called_with(
            url=terraform_connector.root_url
            + PROXY_URI_PATH_WORKSPACE_CONFIGURATION_VERSIONS.format(workspace_id=workspace_id),
            params=pagination_parameters,
            stream=None,
            headers=terraform_connector.headers,
        )
        assert response_configuration_versions == Response[List[ConfigurationVersion]].model_validate(
            tfe_configuration_versions_json
        )
        assert len(response_configuration_versions.data) > 0

    def test_list_organizations(
        self, mock_requests_get, faker, terraform_connector, tfe_organizations_json, pagination_parameters
    ):
        mock_response = Mock()
        mock_response.json.return_value = tfe_organizations_json
        mock_requests_get.return_value = mock_response

        q = faker.word()
        q_email = faker.email()
        q_name = faker.name()
        response_organizations = terraform_connector.list_organizations(
            pagination_parameters=pagination_parameters, q=q, q_email=q_email, q_name=q_name
        )
        mock_requests_get.assert_called_with(
            url=terraform_connector.root_url + PROXY_URI_PATH_ORGANIZATIONS,
            params={"q": q, "q_email": q_email, "q_name": q_name, **pagination_parameters},
            stream=None,
            headers=terraform_connector.headers,
        )
        assert response_organizations == Response[List[Organization]].model_validate(tfe_organizations_json)
        assert len(response_organizations.data) > 0
        assert response_organizations.links is not None
        assert response_organizations.metadata

    def test_list_projects(
        self, mock_requests_get, faker, terraform_connector, tfe_projects_json, pagination_parameters
    ):
        mock_response = Mock()
        mock_response.json.return_value = tfe_projects_json
        mock_requests_get.return_value = mock_response

        organization_name = faker.word()
        q = faker.word()

        response_projects = terraform_connector.list_projects(
            organization_name, pagination_parameters=pagination_parameters, q=q
        )
        mock_requests_get.assert_called_with(
            url=terraform_connector.root_url
            + PROXY_URI_PATH_ORGANIZATION_PROJECTS.format(organization_name=organization_name),
            params={"q": q, **pagination_parameters},
            stream=None,
            headers=terraform_connector.headers,
        )
        assert response_projects == Response[List[Project]].model_validate(tfe_projects_json)
        assert len(response_projects.data) > 0
        assert response_projects.links is not None
        assert response_projects.metadata

    def test_list_provider_versions(self, mock_requests_get, faker, terraform_connector, tfe_provider_versions_json):
        mock_response = Mock()
        mock_response.json.return_value = tfe_provider_versions_json
        mock_requests_get.return_value = mock_response

        organization_name = faker.word()
        registry_provider_name = faker.word()

        response_provider_versions = terraform_connector.list_provider_versions(
            organization_name=organization_name, registry_provider_name=registry_provider_name
        )
        mock_requests_get.assert_called_with(
            url=terraform_connector.root_url
            + PROXY_URI_PATH_ORGANIZATION_REGISTRY_PROVIDER_VERSIONS.format(
                organization_name=organization_name,
                registry_type="private",
                registry_provider_name=registry_provider_name,
            ),
            params=None,
            stream=None,
            headers=terraform_connector.headers,
        )
        assert response_provider_versions == Response[List[ProviderVersion]].model_validate(tfe_provider_versions_json)
        assert len(response_provider_versions.data) > 0

    def test_list_registry_providers(
        self, mock_requests_get, faker, terraform_connector, tfe_providers_json, pagination_parameters
    ):
        mock_response = Mock()
        mock_response.json.return_value = tfe_providers_json
        mock_requests_get.return_value = mock_response

        organization_name = faker.word()
        q = faker.word()

        response_providers = terraform_connector.list_registry_providers(
            organization_name=organization_name, pagination_parameters=pagination_parameters, q=q
        )
        mock_requests_get.assert_called_with(
            url=terraform_connector.root_url
            + PROXY_URI_PATH_ORGANIZATION_REGISTRY_PROVIDERS.format(organization_name=organization_name),
            params={"q": q, **pagination_parameters},
            stream=None,
            headers=terraform_connector.headers,
        )
        assert response_providers == Response[List[Provider]].model_validate(tfe_providers_json)
        assert len(response_providers.data) > 0

    def test_list_runs(self, mock_requests_get, faker, terraform_connector, tfe_runs_json, pagination_parameters):
        mock_response = Mock()
        mock_response.json.return_value = tfe_runs_json
        mock_requests_get.return_value = mock_response

        workspace_id = faker.word()

        response_projects = terraform_connector.list_runs(
            workspace_id=workspace_id, pagination_parameters=pagination_parameters
        )
        mock_requests_get.assert_called_with(
            url=terraform_connector.root_url + PROXY_URI_PATH_WORKSPACE_RUNS.format(workspace_id=workspace_id),
            params=pagination_parameters,
            stream=None,
            headers=terraform_connector.headers,
        )
        assert response_projects == Response[List[Run]].model_validate(tfe_runs_json)
        assert len(response_projects.data) > 0

    def test_list_workspaces(
        self, mock_requests_get, faker, terraform_connector, tfe_workspaces_json, pagination_parameters
    ):
        mock_response = Mock()
        mock_response.json.return_value = tfe_workspaces_json
        mock_requests_get.return_value = mock_response

        organization_name = faker.word()

        response_projects = terraform_connector.list_workspaces(organization_name, pagination_parameters)
        mock_requests_get.assert_called_with(
            url=terraform_connector.root_url
            + PROXY_URI_PATH_ORGANIZATION_WORKSPACES.format(organization_name=organization_name),
            params=pagination_parameters,
            stream=None,
            headers=terraform_connector.headers,
        )
        assert response_projects == Response[List[WorkspaceOutput]].model_validate(tfe_workspaces_json)
        assert len(response_projects.data) > 0

    def test_list_workspace_variables_from_workspace_id(
        self, mock_requests_get, faker, tfe_workspace_variables_json, terraform_connector
    ):
        mock_response = Mock()
        mock_response.json.return_value = tfe_workspace_variables_json
        mock_requests_get.return_value = mock_response

        workspace_id = faker.word()

        response_workspace_variables = terraform_connector.list_workspace_variables(workspace_id=workspace_id)

        assert response_workspace_variables == Response[List[WorkspaceVariable]].model_validate(
            tfe_workspace_variables_json
        )
        mock_requests_get.assert_called_with(
            url=terraform_connector.root_url + PROXY_URI_PATH_WORKSPACE_VARIABLES.format(workspace_id=workspace_id),
            params=None,
            stream=None,
            headers=terraform_connector.headers,
        )
        assert len(response_workspace_variables.data) > 0

    # list_workspace_variables never uses workspace_name because
    # the route fetch_workspace_variables don't accept it as an argument
    # def test_list_workspace_variables_from_workspace_name(
    #     self,
    #     mock_requests_get,
    #     mock_tfe_connector_show_workspace,
    #     faker,
    #     tfe_workspace_variables_json,
    #     terraform_connector
    # ):
    #    mock_response = JSONResponse(
    #     content=tfe_workspace_variables_json,
    #     status_code=200,
    #     headers={"Content-Type": "application/json"}
    # )
    #     mock_requests_get.return_value = mock_response

    #     organization_name = faker.word()
    #     workspace_name = faker.word()
    #     workspace = mock_tfe_connector_show_workspace.return_value

    #     response_workspace_variables = terraform_connector.list_workspace_variables(
    #         organization_name=organization_name,
    #         workspace_name=workspace_name
    #     )

    #     assert response_workspace_variables == Response[List[WorkspaceVariable]].model_validate(
    #         tfe_workspace_variables_json
    #     )
    #     mock_requests_get.assert_called_with(
    #         url=terraform_connector.root_url + PROXY_URI_PATH_WORKSPACE_VARIABLES.format(
    #             workspace_id=workspace.id
    #         ),
    #         params=None,
    #         stream=None,
    #         headers=terraform_connector.headers
    #     )
    #     assert len(response_workspace_variables.data) > 0

    def test_post(self, mock_requests_post, faker, terraform_connector):
        url = faker.uri_path()
        headers = faker.pydict(nb_elements=2)
        data = faker.pydict(nb_elements=2)

        _ = terraform_connector.post(url=url, data=data, headers=headers)
        mock_requests_post.assert_called_with(
            url=terraform_connector.root_url + url, data=data, json=None, files=None, headers=headers
        )

    def test_put(self, mock_requests_put, faker, terraform_connector):
        url = faker.uri_path()
        headers = faker.pydict(nb_elements=2)
        data = faker.pydict(nb_elements=2)

        _ = terraform_connector.put(url=url, data=data, headers=headers)
        mock_requests_put.assert_called_with(
            url=terraform_connector.root_url + url, data=data, json=None, params=None, files=None, headers=headers
        )

    def test_show_workspace_from_workspace_id(self, mock_requests_get, faker, tfe_workspace_json, terraform_connector):
        mock_response = Mock()
        mock_response.json.return_value = tfe_workspace_json
        mock_requests_get.return_value = mock_response

        workspace_id = faker.word()

        workspace = terraform_connector.show_workspace(workspace_id=workspace_id)
        mock_requests_get.assert_called_with(
            url=terraform_connector.root_url + PROXY_URI_PATH_WORKSPACE.format(workspace_id=workspace_id),
            params=None,
            stream=None,
            headers=terraform_connector.headers,
        )
        assert workspace == WorkspaceOutput.model_validate(mock_requests_get().json().get("data"))
        assert workspace == WorkspaceOutput.model_validate(tfe_workspace_json.get("data"))
        assert workspace.locked == workspace.attributes.locked

    def test_show_workspace_from_workspace_name(
        self, mock_requests_get, faker, tfe_workspace_json, terraform_connector
    ):
        mock_response = Mock()
        mock_response.json.return_value = tfe_workspace_json
        mock_requests_get.return_value = mock_response

        organization_name = faker.word()
        workspace_name = faker.word()

        workspace = terraform_connector.show_workspace(
            organization_name=organization_name, workspace_name=workspace_name
        )

        mock_requests_get.assert_called_with(
            url=terraform_connector.root_url
            + PROXY_URI_PATH_ORGANIZATION_WORKSPACE.format(
                organization_name=organization_name, workspace_name=workspace_name
            ),
            params=None,
            stream=None,
            headers=terraform_connector.headers,
        )
        assert workspace == WorkspaceOutput.model_validate(mock_requests_get().json().get("data"))
        assert workspace == WorkspaceOutput.model_validate(tfe_workspace_json.get("data"))
        assert workspace.locked == workspace.attributes.locked

    def test_show_workspace_empty(self, faker, mock_requests_get, terraform_connector):
        with raises(BadRequestConnectorException):
            terraform_connector.show_workspace()

        assert mock_requests_get.call_count == 0

    def test_update_project(self, faker, mock_requests_patch, tfe_project_json, terraform_connector):
        mock_response = Mock()
        mock_response.json.return_value = tfe_project_json
        mock_requests_patch.return_value = mock_response

        project_id = faker.word()
        name = faker.lexify("???????")
        description = faker.sentence()
        payload = ProjectAttributesInput(name=name, description=description)
        project = terraform_connector.update_project(project_id=project_id, payload=payload)

        mock_requests_patch.assert_called_with(
            url=terraform_connector.root_url + PROXY_URI_PATH_PROJECT.format(project_id=project_id),
            json=payload.model_dump(exclude_none=True),
            data=None,
            headers=terraform_connector.headers,
        )
        assert project == Project.model_validate(mock_requests_patch().json().get("data"))
        assert project == Project.model_validate(tfe_project_json.get("data"))

    def test_update_workspace_from_workspace_id(
        self, faker, mock_requests_patch, tfe_workspace_json, terraform_connector
    ):
        mock_response = Mock()
        mock_response.json.return_value = tfe_workspace_json
        mock_requests_patch.return_value = mock_response

        workspace_id = faker.word()
        payload = WorkspaceAttributesInput(description=faker.sentence(), name=faker.word())

        workspace_variable = terraform_connector.update_workspace(payload=payload, workspace_id=workspace_id)

        mock_requests_patch.assert_called_with(
            url=terraform_connector.root_url + PROXY_URI_PATH_WORKSPACE.format(workspace_id=workspace_id),
            json=payload.model_dump(exclude_none=True),
            data=None,
            headers=terraform_connector.headers,
        )
        assert workspace_variable == WorkspaceOutput.model_validate(mock_requests_patch().json().get("data"))
        assert workspace_variable == WorkspaceOutput.model_validate(tfe_workspace_json.get("data"))

    def test_update_workspace_from_workspace_name(
        self, faker, mock_requests_patch, tfe_workspace_json, terraform_connector
    ):
        mock_response = Mock()
        mock_response.json.return_value = tfe_workspace_json
        mock_requests_patch.return_value = mock_response

        organization_name = faker.word()
        workspace_name = faker.word()
        payload = WorkspaceAttributesInput(description=faker.sentence(), name=faker.word())

        workspace_variable = terraform_connector.update_workspace(
            payload=payload,
            organization_name=organization_name,
            workspace_name=workspace_name,
        )

        mock_requests_patch.assert_called_with(
            url=terraform_connector.root_url
            + PROXY_URI_PATH_ORGANIZATION_WORKSPACE.format(
                organization_name=organization_name, workspace_name=workspace_name
            ),
            json=payload.model_dump(exclude_none=True),
            data=None,
            headers=terraform_connector.headers,
        )
        assert workspace_variable == WorkspaceOutput.model_validate(mock_requests_patch().json().get("data"))
        assert workspace_variable == WorkspaceOutput.model_validate(tfe_workspace_json.get("data"))

    def test_update_workspace_variable(
        self, faker, mock_requests_patch, tfe_workspace_variable_json, terraform_connector
    ):
        mock_response = Mock()
        mock_response.json.return_value = tfe_workspace_variable_json
        mock_requests_patch.return_value = mock_response

        workspace_id = faker.word()
        variable_id = faker.word()
        description = faker.sentence()
        hcl = faker.boolean()
        sensitive = faker.boolean()
        value = faker.word()

        payload = WorkspaceVariableAttributesUpdate(description=description, hcl=hcl, sensitive=sensitive, value=value)
        workspace_variable = terraform_connector.update_workspace_variable(
            workspace_id=workspace_id, variable_id=variable_id, payload=payload
        )

        mock_requests_patch.assert_called_with(
            url=terraform_connector.root_url
            + PROXY_URI_PATH_WORKSPACE_VARIABLE.format(workspace_id=workspace_id, variable_id=variable_id),
            json=payload.model_dump(exclude_none=True),
            data=None,
            headers=terraform_connector.headers,
        )
        assert workspace_variable == WorkspaceVariable.model_validate(mock_requests_patch().json().get("data"))
        assert workspace_variable == WorkspaceVariable.model_validate(tfe_workspace_variable_json.get("data"))

    def test_upload_configuration_file(self, mocker, faker, mock_requests_put, terraform_connector):
        upload_url = faker.uri()
        archive_path = faker.file_path(extension="tar.gz")

        mocked_open = mocker.mock_open(read_data=faker.binary())
        mocker.patch("builtins.open", mocked_open)

        terraform_connector.upload_configuration_file(upload_url=upload_url, archive_path=archive_path)

        mock_requests_put.assert_called_once()
        call_kwargs = mock_requests_put.call_args.kwargs
        assert call_kwargs["url"] == terraform_connector.root_url + PROXY_URI_PATH_CONFIGURATION_FILE
        assert call_kwargs["data"] == {"upload_url": upload_url}
        assert call_kwargs["json"] is None
        assert call_kwargs["params"] is None
        assert "archive" in call_kwargs["files"]
