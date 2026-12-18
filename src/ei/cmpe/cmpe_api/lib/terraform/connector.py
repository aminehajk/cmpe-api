"""
Definition of TerraformConnector, a class to interact with cmpe proxy
cmpe proxy insure the connexion between cmpe api and Terraform Enterprise Edition

Documentation : https://developer.hashicorp.com/terraform/enterprise/api-docs/
"""

import time
from collections.abc import Iterable
from pathlib import Path
from typing import Any, BinaryIO

import requests
from fastapi import HTTPException, status
from fastapi.responses import JSONResponse
from loguru import logger

from ei.cmpe.cmpe_api.dependencies.params import PaginationParameters
from ei.cmpe.cmpe_api.exceptions import BadRequestConnectorException
from ei.cmpe.cmpe_api.lib.connector import Connector
from ei.cmpe.cmpe_api.lib.terraform.schemas import (
    Account,
    ConfigurationVersion,
    ConfigurationVersionCreated,
    ConfigurationVersionStatus,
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
from ei.cmpe.cmpe_api.lib.terraform.static import (
    PROXY_URI_PATH_ACCOUNT_DETAILS,
    PROXY_URI_PATH_CONFIGURATION_FILE,
    PROXY_URI_PATH_CONFIGURATION_VERSION,
    PROXY_URI_PATH_ORGANIZATION,
    PROXY_URI_PATH_ORGANIZATION_PROJECTS,
    PROXY_URI_PATH_ORGANIZATION_REGISTRY_PROVIDER_VERSIONS,
    PROXY_URI_PATH_ORGANIZATION_REGISTRY_PROVIDERS,
    PROXY_URI_PATH_ORGANIZATION_WORKSPACE,
    PROXY_URI_PATH_ORGANIZATION_WORKSPACES,
    PROXY_URI_PATH_ORGANIZATIONS,
    PROXY_URI_PATH_PROJECT,
    PROXY_URI_PATH_RUN,
    PROXY_URI_PATH_RUN_APPLY,
    PROXY_URI_PATH_RUN_CANCEL,
    PROXY_URI_PATH_RUN_CREATE,
    PROXY_URI_PATH_RUN_DESTROY,
    PROXY_URI_PATH_WORKSPACE,
    PROXY_URI_PATH_WORKSPACE_CONFIGURATION_VERSIONS,
    PROXY_URI_PATH_WORKSPACE_RUNS,
    PROXY_URI_PATH_WORKSPACE_VARIABLE,
    PROXY_URI_PATH_WORKSPACE_VARIABLES,
)
from ei.cmpe.cmpe_api.schemas import WorkspaceVariableAttributesCreate, WorkspaceVariableAttributesUpdate
from ei.cmpe.cmpe_api.static import PROJECT_NOT_FOUND


class TerraformConnector(Connector):
    def __init__(self, url: str):
        """
        :param url: url to the Terraform api instance
        """
        super().__init__(url=url)

    def get(
        self, url: str | None = None, params: Any | None = None, headers: dict | None = None, *args, **kwargs
    ) -> JSONResponse:
        logger.debug(f"url: '{url}'")
        resp = super().get(url=url, params=params, headers=headers)
        return resp  # type: ignore[return-value]

    def get_workspace(
        self, url: str | None = None, params: Any | None = None, headers: dict | None = None, *args, **kwargs
    ) -> JSONResponse | None:
        try:
            logger.debug(f"url: '{url}'")
            resp = super().get(url=url, params=params, headers=headers)
        except requests.exceptions.HTTPError as e:
            if e.response is not None and e.response.status_code == 404:
                return None
            # raise exceptions for the reste
            raise e
        return resp  # type: ignore[return-value]

    def post(
        self,
        url: str | None = None,
        headers: dict | None = None,
        data: Any | None = None,
        json: dict | None = None,
        *args,
        **kwargs,
    ) -> JSONResponse:
        logger.debug(f"url: '{url}'")
        resp = super().post(url=url, data=data, json=json, headers=headers)
        return resp  # type: ignore[return-value]

    def put(
        self,
        url: str | None = None,
        headers: dict | None = None,
        data: Any | None = None,
        json: dict | None = None,
        params: dict | None = None,
        files: dict[str, BinaryIO] | None = None,
        ignore_root_url: bool = False,
        *args,
        **kwargs,
    ) -> JSONResponse:
        logger.debug(f"url: '{url}'")
        logger.debug(f"json: '{json}'")
        logger.debug(f"headers: '{headers}'")
        resp = super().put(
            url=url, data=data, json=json, params=params, files=files, headers=headers, ignore_root_url=ignore_root_url
        )
        return resp  # type: ignore[return-value]

    @property
    def headers(self) -> dict:
        return {"Content-Type": "application/vnd.api+json"}

    @classmethod
    def _build_pagination_params(
        cls,
        params: dict[str, Any] | None = None,
        page_number: int | None = None,
        page_size: int | None = None,
    ) -> dict[str, Any]:
        """
        Build Terraform pagination parameters

        Documentation : https://developer.hashicorp.com/terraform/enterprise/api-docs#query-parameters
        :param page_number: number of the page to return
        :param page_size: size of items to return per page, maximum is 100
        :return: params updated with pagination parameters
        """
        if not params:
            params = {}

        if page_number:
            params["page[number]"] = page_number
        if page_size:
            params["page[size]"] = page_size
        return params

    @classmethod
    def _build_search_query_params(
        cls,
        params: dict[str, Any] | None = None,
        q: str | None = None,
        q_email: str | None = None,
        q_name: str | None = None,
    ) -> dict[str, Any]:
        """
        Build Terraform search query string parameters

        :param q: optional search query string
        :param q_email: optional search query string on email
        :param q_name: optional search query string on name
        :return: params updated with search query parameters
        """
        if not params:
            params = {}

        if q:
            params["q"] = q
        if q_email:
            params["q[email]"] = q_email
        if q_name:
            params["q[name]"] = q_name
        return params

    def apply_run(self, run_id: str, comment: str | None = None) -> None:
        """
        Applies a run
        :param run_id: id of the run to apply
        :param comment: optional comment about the run
        :raises: HttpError
        """
        url = PROXY_URI_PATH_RUN_APPLY.format(run_id=run_id)
        payload = None
        if comment:
            payload = {"comment": comment}

        self.post(url=url, json=payload)

    def cancel_run(self, run_id: str, comment: str | None = None) -> None:
        """
        Cancel a run
        :param run_id: id of the run to cancel
        :param comment: optional explanation for why the run was canceled
        :raises HTTPError: if the run was not planning
        :raises HTTPError: if the run was not found or user not authorized
        """
        url = PROXY_URI_PATH_RUN_CANCEL.format(run_id=run_id)
        payload = None
        if comment:
            payload = {"comment": comment}

        self.post(url=url, json=payload)

    def create_destroy_run(self, workspace_id: str) -> Run:
        """
        Create a run : perform a plan and apply, using a configuration
        version and the workspace's current variable.
        This method destroys all provisioned resources.
        :param workspace_id:
        :raises: HTTPError
        :return: the run created
        """
        payload = {"workspace_id": workspace_id}
        resp = self.post(PROXY_URI_PATH_RUN_DESTROY, json=payload)
        data = resp.json()  # type: ignore[attr-defined]
        return Run.model_validate(data.get("data"))

    def create_configuration_version(self, workspace_id: str) -> ConfigurationVersionCreated:
        """
        Create a configuration version

        :param workspace_id: id of the workspace to create the new configuration version in
        :raises: HTTPError
        :return: the configuration version created
        """
        url = PROXY_URI_PATH_WORKSPACE_CONFIGURATION_VERSIONS.format(workspace_id=workspace_id)

        resp = self.post(url, headers=self.headers)
        data = resp.json()  # type: ignore[attr-defined]
        return ConfigurationVersionCreated.model_validate(data.get("data"))

    def create_project(self, organization_name: str, payload: ProjectAttributesCommon) -> Project:
        """
        Create a project in an organization

        :param organization_name: name of the create to create the project in
        :param name: name of the project
        :param description: description of the project
        :return: the project created
        """
        url = PROXY_URI_PATH_ORGANIZATION_PROJECTS.format(organization_name=organization_name)
        logger.info(f"Create a project on '{organization_name}', with payload : {payload}")

        resp = self.post(url, json=payload.model_dump(exclude_none=True))
        data = resp.json()  # type: ignore[attr-defined]

        logger.info(f"Response : f{data}")

        return Project.model_validate(data.get("data"))

    def create_run(self, workspace_id: str, configuration_version_id: str) -> Run:
        """
        Create a run : perform a plan and apply, using a configuration
        version and the workspace current variable
        :param workspace_id: id of the workspace on which create a run
        :param configuration_version_id: id of the configuration version to run
        :raises: HTTPError
        :return: the run created
        """
        payload = {"workspace_id": workspace_id, "configuration_version_id": configuration_version_id}

        resp = self.post(PROXY_URI_PATH_RUN_CREATE, json=payload)
        data = resp.json()  # type: ignore[attr-defined]
        return Run.model_validate(data.get("data"))

    def create_workspace(
        self, organization_name: str, tfe_project_id: str, payload: WorkspaceAttributesInput
    ) -> WorkspaceOutput:
        """
        Create a workspace
        :param organization_name: name of the organization in which create a project
        :param workspace_name: name of the workspace to create
        :param description: description of the workspace to create
        :return: the workspace create
        """
        url = PROXY_URI_PATH_ORGANIZATION_WORKSPACES.format(organization_name=organization_name)
        logger.info(f"Creating workspace with : {payload}")

        post_payload = {"tfe_project_id": tfe_project_id, **payload.model_dump(exclude_none=True)}
        resp = self.post(url, json=post_payload)

        data = resp.json()  # type: ignore[attr-defined]

        logger.info(f"Response : {data}")

        return WorkspaceOutput.model_validate(data.get("data"))

    def create_workspace_variable(
        self, workspace_id: str, workspace_variable: WorkspaceVariableAttributesCreate
    ) -> WorkspaceVariable:
        """
        Create a variable in a workspace

        Documentation : https://developer.hashicorp.com/terraform/enterprise/api-docs/workspace-variables#create-a-variable
        :param workspace_id: id of the workspace to create the variable in
        :param key: the name of the variable
        :param description: description of the variable
        :param category: whether this is a Terraform or environment variables, either "terraform" or "env"
        :param hcl: boolean, whether to evaluate the value of the variable as a string of HCL code
        :param sensitive: boolean, whether the value is sensitive
        :param value: value of the variable
        :raises HTTPError:
        :raises ValueError: if the key provided is not validated
        :return: the workspace variable created
        """
        url = PROXY_URI_PATH_WORKSPACE_VARIABLES.format(workspace_id=workspace_id)
        resp = self.post(url, json=workspace_variable.model_dump())
        data = resp.json()  # type: ignore[attr-defined]
        logger.info(f"Response : {data}")

        return WorkspaceVariable.model_validate(data.get("data"))

    def delete_project(self, project_id: str) -> None:
        """
        Delete a project
        :param project_id: id of the project to delete
        :raises HTTPError: with status code 403 if the user is not authorized to perform a force delete on the project
        :raises HTTPError: with status code 404 if the project is not found,
        or user unauthorized to perform project delete
        """
        url = PROXY_URI_PATH_PROJECT.format(project_id=project_id)
        self.delete(url)
        logger.info(f"Delete project '{project_id}'")

    def delete_workspace_variable(self, workspace_id: str, variable_id: str) -> None:
        """
        Delete variable from a workspace
        :param workspace_id: id of the workspace that owns the variable
        :param variable_id: id of the variable to be deleted
        :raises: HTTPError
        """
        url = PROXY_URI_PATH_WORKSPACE_VARIABLE.format(workspace_id=workspace_id, variable_id=variable_id)
        self.delete(url)
        logger.info(f"Variable '{variable_id}' deleted from workspace '{workspace_id}'")

    def get_account_details(self) -> Account:
        """
        Get the account details

        :raises: HTTPError
        :return: the account
        """
        resp = self.get(PROXY_URI_PATH_ACCOUNT_DETAILS)
        data = resp.json()  # type: ignore[attr-defined]
        return Account.model_validate(data.get("data"))

    def get_configuration_version(self, configuration_id: str) -> ConfigurationVersion:
        """
        Get a Configuration Version
        :param configuration_id: id of the organization
        :raises: HTTPError
        :return: the configuration version
        """
        url = PROXY_URI_PATH_CONFIGURATION_VERSION.format(configuration_id=configuration_id)
        resp = self.get(url)
        data = resp.json()  # type: ignore[attr-defined]
        return ConfigurationVersion.model_validate(data.get("data"))

    def wait_configuration_version_ready(
        self,
        configuration_id: str,
        timeout_s: int = 60,
        interval_s: float = 2.0,
        ready_statuses: Iterable[str] | None = None,
    ) -> ConfigurationVersion:
        """
        Wait that configuration-version is ready to be run, as TFE manage in a async wait the file being uploaded
        """
        if ready_statuses is None:
            ready_statuses = [ConfigurationVersionStatus.UPLOADED.value]

        deadline = time.time() + timeout_s
        last_status = None

        while time.time() < deadline:
            cv = self.get_configuration_version(configuration_id)
            cv_status = getattr(getattr(cv, "attributes", None), "status", None)
            cv_status_value = getattr(cv_status, "value", cv_status)
            err = getattr(getattr(cv, "attributes", None), "error", None)
            err_msg = getattr(getattr(cv, "attributes", None), "error_message", None) or getattr(
                getattr(cv, "attributes", None), "error-message", None
            )

            last_status = cv_status
            logger.debug(
                f"wait_configuration_version_ready: cv_id={configuration_id} cv_status={cv_status} cv_status_value={cv_status_value} err={err} err_msg={err_msg}"
            )

            if err or err_msg:
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    detail=f"Configuration version error: {err_msg or err}",
                )

            if cv_status_value in ready_statuses:
                return cv

            time.sleep(interval_s)

        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Configuration version still being processed after {timeout_s}s (last status={last_status})",
        )

    def get_organization(self, organization_name: str) -> Organization:
        """
        Get an organization

        Documentation : https://developer.hashicorp.com/terraform/enterprise/api-docs/organizations#show-an-organization
        :param organization_name: name of the organization
        :raises: HTTPError
        :return: the organization
        """
        url = PROXY_URI_PATH_ORGANIZATION.format(organization_name=organization_name)
        resp = self.get(url)
        data = resp.json()  # type: ignore[attr-defined]
        return Organization.model_validate(data.get("data"))

    def get_project(self, project_id: str) -> Project:
        """
        Get a project
        :param project_id: id of the project
        :raises: HTTPError
        :return: the project
        """
        url = PROXY_URI_PATH_PROJECT.format(project_id=project_id)
        resp = self.get(url)
        data = resp.json()  # type: ignore[attr-defined]
        return Project.model_validate(data.get("data"))

    def get_project_from_name(self, organization_name: str, tfe_project_name: str) -> Project:
        """
        Fetch and describe a project by name
        :param organization_name: name of the organization
        :param tfe_project_name: name of the tfe project
        :raises: HTTPError
        :return: the project
        """
        projects = self.list_projects(organization_name=organization_name, q=tfe_project_name)

        if not projects.data or (projects.data and len(projects.data) == 0):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=PROJECT_NOT_FOUND.format(tfe_project_name=tfe_project_name),
            )

        if isinstance(projects.data, list):
            return projects.data[0]
        return projects.data

    def get_run_details(self, run_id: str) -> Run:
        """
        Get details of a specific run
        :param run_id: id of the run
        :raises HTTPError: with 404 code if the run is not found or user is not authorized
        :return: the run found
        """
        url = PROXY_URI_PATH_RUN.format(run_id=run_id)
        resp = self.get(url)
        data = resp.json()  # type: ignore[attr-defined]
        return Run.model_validate(data.get("data"))

    def list_configuration_versions(
        self, workspace_id: str, pagination_parameters: PaginationParameters
    ) -> Response[list[ConfigurationVersion]]:
        """
        List configuration versions
        :param workspace_id: id of the the workspace to list configurations from
        :param page_number: page to return, optional, default to first page if omitted
        :param page_size: number of organizations per page, optional, default to 20 if omitted
        :return: a Terraform response with a list of organizations
        """
        url = PROXY_URI_PATH_WORKSPACE_CONFIGURATION_VERSIONS.format(workspace_id=workspace_id)
        resp = self.get(url, params=pagination_parameters)
        data = resp.json()  # type: ignore[attr-defined]
        return Response[list[ConfigurationVersion]].model_validate(data)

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
        params = {"q": q, "q_email": q_email, "q_name": q_name, **pagination_parameters}
        resp = self.get(PROXY_URI_PATH_ORGANIZATIONS, params=params)
        data = resp.json()  # type: ignore[attr-defined]
        return Response[list[Organization]].model_validate(data)

    def list_projects(
        self,
        organization_name: str,
        pagination_parameters: PaginationParameters | None = None,
        q: str | None = None,
    ) -> Response[list[Project]]:
        """
        List projects from an organization

        Documentation : https://developer.hashicorp.com/terraform/enterprise/api-docs/projects#list-projects
        :param organization_name: name of the organization to list the projects of
        :param q: optional search query string on project name, case sensitive
        :param page_number: page to return, optional, default to first page if omitted
        :param page_size: number of projects per page, optional, default to 20 if omitted
        :return: a Terraform response with a list of projects
        """
        url = PROXY_URI_PATH_ORGANIZATION_PROJECTS.format(organization_name=organization_name)

        if pagination_parameters is None:
            pagination_parameters = {"page_number": None, "page_size": None}
        # Build params
        params = {"q": q, **pagination_parameters}
        resp = self.get(url, params=params)
        data = resp.json()  # type: ignore[attr-defined]
        return Response[list[Project]].model_validate(data)

    def list_provider_versions(
        self, organization_name: str, registry_provider_name: str
    ) -> Response[list[ProviderVersion]]:
        """
        Get all versions for a single provider

        Documentation: https://developer.hashicorp.com/terraform/enterprise/api-docs/private-registry/provider-versions-platforms#get-all-versions-for-a-single-provider
        :param organization_name: name of the organization
        :param name: name of the provider
        :return: a Terraform response with a list of provider versions
        """
        registry_type = "private"

        url = PROXY_URI_PATH_ORGANIZATION_REGISTRY_PROVIDER_VERSIONS.format(
            organization_name=organization_name,
            registry_type=registry_type,
            registry_provider_name=registry_provider_name,
        )

        resp = self.get(url)
        data = resp.json()  # type: ignore[attr-defined]
        return Response[list[ProviderVersion]].model_validate(data)

    def list_runs(self, workspace_id: str, pagination_parameters: PaginationParameters) -> Response[list[Run]]:
        """
        List runs in a workspace
        :param workspace_id: id of the workspace to list runs for
        :param page_number: page to return, optional, default to first page if omitted
        :param page_size: number of runs per page, optional, default to 20 if omitted
        :return: a Terraform response with a list of runs
        """
        url = PROXY_URI_PATH_WORKSPACE_RUNS.format(workspace_id=workspace_id)
        resp = self.get(url, params=pagination_parameters)
        data = resp.json()  # type: ignore[attr-defined]
        return Response[list[Run]].model_validate(data)

    def list_workspaces(
        self, organization_name: str, pagination_parameters: PaginationParameters
    ) -> Response[list[WorkspaceOutput]]:
        """
        List workspaces from an organization
        :param organization_name: name of the organization to list the workspaces of
        :param page_number: page to return, optional, default to first page if omitted
        :param page_size: number of projects per page, optional, default to 20 if omitted
        :return: a Terraform response with a list of workspaces
        """
        url = PROXY_URI_PATH_ORGANIZATION_WORKSPACES.format(organization_name=organization_name)

        resp = self.get(url, params=pagination_parameters)
        data = resp.json()  # type: ignore[attr-defined]
        return Response[list[WorkspaceOutput]].model_validate(data)

    def list_workspace_variables(self, workspace_id: str) -> Response[list[WorkspaceVariable]]:
        """
        List variables from a workspace
        :param workspace_id: id of the workspace
        :raises: HTTPError
        :return: a Terraform response with a list of workspace variables
        """
        url = PROXY_URI_PATH_WORKSPACE_VARIABLES.format(workspace_id=workspace_id)
        resp = self.get(url)
        data = resp.json()  # type: ignore[attr-defined]
        return Response[list[WorkspaceVariable]].model_validate(data)

    def list_registry_providers(
        self, organization_name: str, pagination_parameters: PaginationParameters, q: str | None = None
    ) -> Response[list[Provider]]:
        """
        List the providers included in the private registry for an organization
        :param organization_name: name of the organization
        :param q: optional search query string on project name, case sensitive
        :param page_number: page to return, optional, default to first page if omitted
        :param page_size: number of projects per page, optional, default to 20 if omitted
        :raises HTTPError: with 404 code if the providers is not found or user unauthorized to perform action
        :return: a Terraform response with a list of providers
        """
        url = PROXY_URI_PATH_ORGANIZATION_REGISTRY_PROVIDERS.format(organization_name=organization_name)

        # Build params
        params = {"q": q, **pagination_parameters}

        resp = self.get(url, params=params)
        data = resp.json()  # type: ignore[attr-defined]
        return Response[list[Provider]].model_validate(data)

    def show_workspace(
        self,
        workspace_id: str | None = None,
        organization_name: str | None = None,
        workspace_name: str | None = None,
    ) -> WorkspaceOutput | None:
        """
        Fetch and describe a workspace by :
         - its id
         OR
         - by its name and its organization name

        :param workspace_id: if of the workspace
        :param organization_name: name of the organization
        :param workspace_name: name of the workspace
        :raises: HTTPError
        :return: the workspace data
        """
        if workspace_id:
            url = PROXY_URI_PATH_WORKSPACE.format(workspace_id=workspace_id)
        elif organization_name and workspace_name:
            url = PROXY_URI_PATH_ORGANIZATION_WORKSPACE.format(
                organization_name=organization_name, workspace_name=workspace_name
            )
        else:
            raise BadRequestConnectorException("Either define workspace_id or organization_name and workspace_name.")

        resp = self.get_workspace(url)
        if resp is None:
            return None
        data = resp.json()  # type: ignore[attr-defined]
        return WorkspaceOutput.model_validate(data.get("data"))

    def upload_configuration_file(self, upload_url: str, archive_path: str) -> None:
        """
        Upload a  configuration files
        The url is provided in the `upload-url` attribute when creating a
        `configuration-versions` resource.
        After creation, the URL is hidden and no longer available.

        :param upload_url: upload url of the configuration file
        :param archive: file-like, archive to upload
        """
        logger.info(f"Upload URL: {upload_url}")
        logger.info(f"archive_path: {archive_path}")
        filename = Path(archive_path).name
        logger.info(f"filename: {filename}")
        logger.info(f"targeted url: {PROXY_URI_PATH_CONFIGURATION_FILE}")
        with open(archive_path, "rb") as f:
            data = {
                "upload_url": upload_url,
            }
            files = {
                "archive": (filename, f, "application/gzip"),
            }

            logger.info("before put config file")
            self.put(
                PROXY_URI_PATH_CONFIGURATION_FILE,
                data=data,
                files=files,
            )

    def update_project(self, project_id: str, payload: ProjectAttributesInput) -> Project:
        """
        Update a project
        :param project_id: id of the project
        :param payload: pydantic shemas with the name and description of the project
        :return: the project updated
        """
        url = PROXY_URI_PATH_PROJECT.format(project_id=project_id)
        logger.info(f"Update project '{project_id}', with payload : {payload}")

        resp = self.patch(url, json=payload.model_dump(exclude_none=True), headers=self.headers)
        data = resp.json()

        logger.info("Response : ", data)

        return Project.model_validate(data.get("data"))

    def update_workspace(
        self,
        payload: WorkspaceAttributesInput,
        organization_name: str | None = None,
        workspace_name: str | None = None,
        workspace_id: str | None = None,
    ) -> WorkspaceOutput:
        """
        Update a workspace
        :param organization_name: name of the organization to which the workspace to edit belong
        :param workspace_name: name of the workspace to update
        :param workspace_id: id of the workspace that owns the variable
        :param name: new name of the workspace
        :param description: new description of the workspace
        :raises BadRequestConnectorException: if neither workspace_id or
        organization_name and workspace_name are defined
        :return: the workspace updated
        """
        if workspace_id:
            url = PROXY_URI_PATH_WORKSPACE.format(workspace_id=workspace_id)
        elif organization_name and workspace_name:
            url = PROXY_URI_PATH_ORGANIZATION_WORKSPACE.format(
                organization_name=organization_name, workspace_name=workspace_name
            )
        else:
            raise BadRequestConnectorException("Either define workspace_id or organization_name and workspace_name.")

        resp = self.patch(url, json=payload.model_dump(exclude_none=True), headers=self.headers)
        data = resp.json()

        return WorkspaceOutput.model_validate(data.get("data"))

    def update_workspace_variable(
        self, workspace_id: str, variable_id: str, payload: WorkspaceVariableAttributesUpdate
    ) -> WorkspaceVariable:
        """
        Update a variable from a workspace
        :param workspace_id: id of the workspace that owns the variable
        :param variable_id: id of the variable to edit
        :param value: new value of the variable
        :param description: new description of the variable
        :param hcl: boolean, whether to evaluate the value of the variable as a string of HCL code
        :param sensitive: boolean, whether the value is sensitive
        :return: the variable updated
        """
        url = PROXY_URI_PATH_WORKSPACE_VARIABLE.format(workspace_id=workspace_id, variable_id=variable_id)
        logger.info(f"Update variable '{variable_id}' from workspace '{workspace_id}', with payload : ", payload)

        resp = self.patch(url, json=payload.model_dump(exclude_none=True), headers=self.headers)
        data = resp.json()

        logger.info(f"Response : {data}")

        return WorkspaceVariable.model_validate(data.get("data"))
