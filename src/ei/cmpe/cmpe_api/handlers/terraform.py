"""
Module for handling Terraform processes
"""

from os import PathLike, path
from typing import Any

from loguru import logger

from ei.cmpe.cmpe_api.dependencies.params import PaginationParameters
from ei.cmpe.cmpe_api.lib import TerraformConnector
from ei.cmpe.cmpe_api.lib.terraform.schemas import (
    ConfigurationVersion,
    Organization,
    Project,
    ProjectAttributesCommon,
    ProjectAttributesInput,
    Provider,
    Response,
    Run,
    WorkspaceAttributesInput,
    WorkspaceOutput,
    WorkspaceVariable,
)
from ei.cmpe.cmpe_api.schemas import WorkspaceVariableAttributesCreate, WorkspaceVariableAttributesUpdate


class TerraformHandler:
    def __init__(self, url: str):
        self.tfe_connector = TerraformConnector(url=url)

    def add_workspace_variables(
        self, workspace_id: str, service_template: list[dict[str, Any]], input_request: dict[str, Any]
    ) -> list[WorkspaceVariable]:
        """
        Add variables to workspace
        All workspace variables are cleared before being created.
        :param workspace_id: id of the workspace
        :param service_template: template of variables to use
        :param input_request: user input of variable accordingly to the template
        :return: the workspace variables (created, or remaining)
        """
        # Clearing workspace variables
        self.clear_workspace_variables(workspace_id=workspace_id)

        # Create list of variable to add
        variables = []
        for template in service_template:
            # Get user defined variable
            for service_name, form in input_request.items():
                variable_name = template["name"]
                variable = template.copy()
                # Get user defined variable value
                value = form.get(variable_name, template["default"])
                # Add attributes
                variable["service"] = service_name
                variable["value"] = value
                variables.append(variable)

        for variable in variables:
            description = variable["description"]
            hcl = variable["hcl"]
            name = variable["name"]
            sensitive = variable["sensitive"]
            service = variable["service"]
            value = variable["value"]

            # Create workspace variable
            # as the workspace variables has been cleared, there is no need
            # to update any
            _ = self.create_workspace_variable(
                workspace_id=workspace_id,
                workspace_variable=WorkspaceVariableAttributesCreate(
                    service=service, name=name, description=description, hcl=hcl, sensitive=sensitive, value=value
                ),
            )

        return self.list_workspace_variables(workspace_id)

    def apply_run(self, run_id: str, comment: str | None = None) -> None:
        """
        Apply a run
        The request to perform is queued.
        :param run_id: id of the run to apply
        :param comment: optional comment about the run
        :raises HTTPError: with status code 409, if the run was not paused for confirmation
        """
        self.tfe_connector.apply_run(run_id=run_id, comment=comment)

    def cancel_run(self, run_id: str, comment: str | None = None) -> None:
        """
        Cancel a run
        The request to perform is queued.
        :param run_id: id of the run to cancel
        :param comment: optional explanation for why the run was canceled
        :raises HTTPError: if the run was not planning or applying
        :raises HTTPError: if the run is not found or user not authorized
        """
        self.tfe_connector.cancel_run(run_id=run_id, comment=comment)

    def clear_workspace_variables(self, workspace_id: str):
        """
        Clear and delete all variables in a workspace
        :param workspace_id: id of the workspace
        """
        workspace_variables = self.list_workspace_variables(workspace_id=workspace_id)

        for variable in workspace_variables:
            self.tfe_connector.delete_workspace_variable(workspace_id=workspace_id, variable_id=variable.id)

    def create_destroy_run(self, workspace_id: str) -> Run:  # ToDo: consider adding stage, workspace etc.
        """
        Destroy all resources from a workspace
        :param workspace_id: id of the worspace to destroy ressources from
        :return: a terraform run details dict
        """
        return self.tfe_connector.create_destroy_run(workspace_id=workspace_id)

    def create_project(self, organization_name: str, payload: ProjectAttributesCommon) -> Project:
        """
        Create a project
        :param organization_name: name of the organization to create the project in
        :param payload: pydantic schema used as payload of the project to create
        """
        project = self.tfe_connector.create_project(organization_name=organization_name, payload=payload)
        return project

    def create_run(self, workspace_id: str, archive_path: PathLike) -> Run:
        """
        Launch a run
        1. Create a configuration version
        2. Upload a configuration version file
        3. Wait until configuration file really ready
        4. Create a run
        :param workspace_id: id of the workspace to which create a run
        :param archive_path:
        """
        logger.debug(f"workspace_id: '{workspace_id}' / archive_path: '{archive_path}'")
        configuration_version = self.tfe_connector.create_configuration_version(workspace_id=workspace_id)
        configuration_version_id = configuration_version.id
        logger.debug(f"configuration-version: '{configuration_version}'")
        logger.debug(f"configuration-version-id: '{configuration_version_id}'")
        logger.debug(f"archive_path: '{archive_path}'")
        archive_filename = path.basename(archive_path)
        logger.debug(f"archive_filename: '{archive_filename}'")

        # with open(archive_path, "rb") as archive:
        self.tfe_connector.upload_configuration_file(
            upload_url=configuration_version.upload_url, archive_path=archive_path
        )

        self.tfe_connector.wait_configuration_version_ready(configuration_id=configuration_version_id)

        logger.debug(f"create run requested: wks-id'{workspace_id}' / conf-id'{configuration_version_id}'")
        run = self.tfe_connector.create_run(
            workspace_id=workspace_id, configuration_version_id=configuration_version_id
        )
        return run

    def create_workspace(
        self, organization_name: str, tfe_project_id: str, payload: WorkspaceAttributesInput
    ) -> WorkspaceOutput:
        """
        Create workspace
        :param organization_name: name of the organization where to create a workspace
        :param payload: pydantic schema used as payload of the workspace to create
        :return: the workspace created
        """
        workspace = self.tfe_connector.create_workspace(
            organization_name=organization_name, tfe_project_id=tfe_project_id, payload=payload
        )
        return workspace

    def create_workspace_variable(
        self, workspace_id: str, workspace_variable: WorkspaceVariableAttributesCreate
    ) -> WorkspaceVariable:
        """
        Create a workspace variable
        :param workspace_id: id of the workspace
        :param payload: pydantic schema used as payload of the workspace variable to create
        :return: the workspace variable created
        """
        return self.tfe_connector.create_workspace_variable(
            workspace_id=workspace_id, workspace_variable=workspace_variable
        )

    def delete_project(self, project_id: str) -> None:
        """
        Delete a project
        :param project_id: id of the project to delete
        """
        self.tfe_connector.delete_project(project_id=project_id)

    def delete_workspace_variable(self, workspace_id: str, variable_id: str) -> None:
        """
        Delete a workspace variable
        :param workspace_id: id of the workspace
        :param variable_id: id of te variable
        """
        self.tfe_connector.delete_workspace_variable(workspace_id=workspace_id, variable_id=variable_id)

    def get_organization(self, name: str) -> Organization:
        """
        Get an organization from its name
        :param name: name of the organization
        :return: the organization found
        """
        return self.tfe_connector.get_organization(name)

    def get_configuration_version(self, configuration_id: str) -> ConfigurationVersion:
        """
        Get a configuration version
        :param configuration_id: id of the configuration version
        :return: the configuration version found
        """
        return self.tfe_connector.get_configuration_version(configuration_id)

    def get_project(self, project_id: str) -> Project:
        """
        Get a project
        :param project_id: id of the project
        :return: the project found
        """
        return self.tfe_connector.get_project(project_id)

    def get_project_from_name(self, organization_name: str, tfe_project_name: str) -> Project:
        """
        Get a project from an organization and a project name
        :param organization_name: name of the organization
        :param tfe_project_name: name of the tfe project
        :raises HTTPError:
        :return: the project
        """
        return self.tfe_connector.get_project_from_name(
            organization_name=organization_name, tfe_project_name=tfe_project_name
        )

    def get_run(self, run_id: str) -> Run:
        """
        Get a terraform run
        :param run_id: id of the run to fetch
        :raises HTTPError:
        :return: the terraform run
        """
        return self.tfe_connector.get_run_details(run_id)

    def get_status(self) -> bool:
        """
        Get the health status of the terraform instance
        :return: True if Terraform is available, False otherwise
        """
        try:
            self.tfe_connector.get_account_details()
        except Exception as e:
            logger.warning(str(e))
            return False
        else:
            return True

    def get_workspace(self, organization_name: str, workspace_name: str) -> WorkspaceOutput | None:
        """
        Get a workspace from an organization and a workspace name
        :param organization_name: name of the organization
        :param workspace_name: name of the workspace
        :raises HTTPError:
        :return: the workspace
        """
        return self.tfe_connector.show_workspace(organization_name=organization_name, workspace_name=workspace_name)

    def get_workspace_from_id(self, workspace_id: str) -> WorkspaceOutput | None:
        """
        Get a workspace from an id
        :param workspace_id: id of the workspace
        :raises HTTPError:
        :return: the workspace
        """
        return self.tfe_connector.show_workspace(workspace_id=workspace_id)

    def list_configuration_versions(
        self, workspace_id: str, pagination_parameters: PaginationParameters
    ) -> Response[list[ConfigurationVersion]]:
        """
        List configurations versions of a workspace
        :param workspace_id: id of the workspace to list configurations from
        :param page_number: page to return, optional, default to first page if omitted
        :param page_size: number of configuration versions per page, optional, default to 20 if omitted
        :return: a Terraform response with a list of configuration versions
        """
        return self.tfe_connector.list_configuration_versions(workspace_id, pagination_parameters)

    def list_organizations(
        self,
        pagination_parameters: PaginationParameters,
        q: str | None = None,
        q_email: str | None = None,
        q_name: str | None = None,
    ) -> Response[list[Organization]]:
        """
        List organizations
        :param q: optional search query string
        :param q_email: optional search query string on notification email
        :param q_name: optional search query string on organization name
        :param page_number: page to return, optional, default to first page if omitted
        :param page_size: number of organizations per page, optional, default to 20 if omitted
        :return: a Terraform response with a list of organizations
        """
        return self.tfe_connector.list_organizations(pagination_parameters, q, q_email, q_name)

    def list_projects(
        self, organization_name: str, pagination_parameters: PaginationParameters, q: str | None = None
    ) -> Response[list[Project]]:
        """
        List projects from an organization

        :param organization_name: name of the organization to list the projects of
        :param q: optional search query string on project name, case sensitive
        :param page_number: page to return, optional, default to first page if omitted
        :param page_size: number of projects per page, optional, default to 20 if omitted
        :return: a Terraform response with a list of projects
        """
        return self.tfe_connector.list_projects(organization_name, pagination_parameters, q)

    def list_registry_providers(
        self,
        organization_name: str,
        pagination_parameters: PaginationParameters,
        q: str | None = None,
    ) -> Response[list[Provider]]:
        """
        List the providers included in the private registry for an organization
        """
        return self.tfe_connector.list_registry_providers(
            organization_name=organization_name, pagination_parameters=pagination_parameters, q=q
        )

    def list_runs(self, workspace_id: str, pagination_parameters: PaginationParameters) -> Response[list[Run]]:
        """
        List runs from a workspace

        :param workspace_id: id of the workspaces to list runs of
        :param page_number: page to return, optional, default to first page if omitted
        :param page_size: number of runs per page, optional, default to 20 if omitted
        :return: a Terraform response with a list of runs
        """
        return self.tfe_connector.list_runs(workspace_id, pagination_parameters)

    def list_workspace_variables(self, workspace_id: str) -> list[WorkspaceVariable]:
        """
        List variables from a workspace
        :param workspace_id: id of the workspace to fetch variables from
        :return: a list of workspace variables
        """
        terraform_response = self.tfe_connector.list_workspace_variables(workspace_id=workspace_id)
        return terraform_response.data

    def list_workspaces(
        self, organization_name: str, pagination_parameters: PaginationParameters
    ) -> Response[list[WorkspaceOutput]]:
        """
        List workspaces from an organization

        :param organization_name: name of the workspaces to list the projects of
        :param page_number: page to return, optional, default to first page if omitted
        :param page_size: number of workspaces per page, optional, default to 20 if omitted
        :return: a Terraform response with a list of workspaces
        """
        return self.tfe_connector.list_workspaces(organization_name, pagination_parameters)

    def update_project(self, project_id: str, payload: ProjectAttributesInput) -> Project:
        """
        Update a project
        :param project_id: id of the project
        :param payload: pydantic schema used as payload of the project to update
        :return: the project updated
        """
        project = self.tfe_connector.update_project(project_id=project_id, payload=payload)
        return project

    def update_workspace(
        self, organization_name: str, workspace_name: str, payload: WorkspaceAttributesInput
    ) -> WorkspaceOutput:
        """
        Update a workspace
        :param organization_name: name of the organization
        :param workspace_name: name of the workspace
        :param payload: pydantic schema used as payload of the workspace to update
        :return: the workspace updated
        """
        workspace_variable = self.tfe_connector.update_workspace(
            payload=payload, organization_name=organization_name, workspace_name=workspace_name
        )
        return workspace_variable

    def update_workspace_from_id(self, workspace_id: str, payload: WorkspaceAttributesInput) -> WorkspaceOutput:
        """
        Update a workspace
        :param workspace_id: id of the workspace
        :param payload: pydantic schema used as payload of the workspace to update
        :return: the workspace updated
        """
        workspace_variable = self.tfe_connector.update_workspace(payload=payload, workspace_id=workspace_id)
        return workspace_variable

    def update_workspace_variable(
        self, workspace_id: str, variable_id: str, payload: WorkspaceVariableAttributesUpdate
    ) -> WorkspaceVariable:
        """
        Update a workspace variable
        :param workspace_id: id of the workspace
        :param variable_id: id of the variable
        :param payload: pydantic schema used as payload of the workspace variable to update
        :return: the variable updated
        """
        workspace_variable = self.tfe_connector.update_workspace_variable(
            workspace_id=workspace_id, variable_id=variable_id, payload=payload
        )
        return workspace_variable
