"""
Module of definition of constants used for Terraform
"""

PROXY_ORGANIZATION = "ei-cloud"
TERRAFORM = "terraform"
PROXY_URI_PATH_ACCOUNT_DETAILS = TERRAFORM + "/account/details/"

PROXY_URI_PATH_CONFIGURATION_VERSION = TERRAFORM + "/configuration-versions/{configuration_id}/"

PROXY_URI_PATH_CONFIGURATION_FILE = TERRAFORM + "/configuration_file/upload/"

PROXY_URI_PATH_ORGANIZATIONS = TERRAFORM + "/organizations/"
PROXY_URI_PATH_ORGANIZATION = TERRAFORM + "/organizations/{organization_name}"
PROXY_URI_PATH_ORGANIZATION_WORKSPACES = TERRAFORM + "/organizations/{organization_name}/workspaces/"
PROXY_URI_PATH_ORGANIZATION_WORKSPACE = TERRAFORM + "/organizations/{organization_name}/workspaces/{workspace_name}"
PROXY_URI_PATH_ORGANIZATION_PROJECTS = TERRAFORM + "/organizations/{organization_name}/projects/"
PROXY_URI_PATH_ORGANIZATION_REGISTRY_PROVIDERS = TERRAFORM + "/organizations/{organization_name}/registry-providers/"
PROXY_URI_PATH_ORGANIZATION_REGISTRY_PROVIDER_VERSIONS = (
    TERRAFORM
    + "/organizations/{organization_name}/registry-providers/{registry_type}/{organization_name}/{registry_provider_name}/versions/"
)

PROXY_URI_PATH_PROJECT = TERRAFORM + "/projects/{project_id}/"

PROXY_URI_PATH_RUNS = TERRAFORM + "/runs/"
PROXY_URI_PATH_RUN_CREATE = TERRAFORM + "/runs/create"
PROXY_URI_PATH_RUN_DESTROY = TERRAFORM + "/runs/destroy"
PROXY_URI_PATH_RUN = TERRAFORM + "/runs/{run_id}/"
PROXY_URI_PATH_RUN_APPLY = TERRAFORM + "/runs/{run_id}/apply/"
PROXY_URI_PATH_RUN_CANCEL = TERRAFORM + "/runs/{run_id}/cancel/"

PROXY_URI_PATH_WORKSPACES = TERRAFORM + "/workspaces/"
PROXY_URI_PATH_WORKSPACE = TERRAFORM + "/workspaces/{workspace_id}/"
PROXY_URI_PATH_WORKSPACE_CONFIGURATION_VERSIONS = TERRAFORM + "/workspaces/{workspace_id}/configuration-versions/"
PROXY_URI_PATH_WORKSPACE_RUNS = TERRAFORM + "/workspaces/{workspace_id}/runs/"
PROXY_URI_PATH_WORKSPACE_VARIABLES = TERRAFORM + "/workspaces/{workspace_id}/vars/"
PROXY_URI_PATH_WORKSPACE_VARIABLE = TERRAFORM + "/workspaces/{workspace_id}/vars/{variable_id}/"
