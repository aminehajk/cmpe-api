import json
from typing import Dict

from pytest import fixture


@fixture
def tfe_account_json() -> Dict:
    with open("./tests/fixtures/files/terraform/tfe_account.json") as f:
        data = json.load(f)
    yield data


@fixture
def tfe_configuration_version_json() -> Dict:
    with open("./tests/fixtures/files/terraform/tfe_configuration_version.json") as f:
        data = json.load(f)
    yield data


@fixture
def tfe_configuration_version_created_json() -> Dict:
    with open("./tests/fixtures/files/terraform/tfe_configuration_version_created.json") as f:
        data = json.load(f)
    yield data


@fixture
def tfe_configuration_versions_json() -> Dict:
    with open("./tests/fixtures/files/terraform/tfe_configuration_versions.json") as f:
        data = json.load(f)
    yield data


@fixture
def tfe_organization_json(faker, tfe_organizations_json) -> Dict:
    organizations = tfe_organizations_json.get("data")
    return {"data": faker.random_element(organizations)}


@fixture
def tfe_organizations_json() -> Dict:
    with open("./tests/fixtures/files/terraform/tfe_organizations.json") as f:
        data = json.load(f)
    yield data


@fixture
def tfe_project_json(faker, tfe_projects_json) -> Dict:
    projects = tfe_projects_json.get("data")
    return {"data": faker.random_element(projects)}


@fixture
def tfe_projects_json() -> Dict:
    with open("./tests/fixtures/files/terraform/tfe_projects.json") as f:
        data = json.load(f)
    yield data


@fixture
def tfe_providers_json() -> Dict:
    with open("./tests/fixtures/files/terraform/tfe_providers.json") as f:
        data = json.load(f)
    yield data


@fixture
def tfe_provider_versions_json() -> Dict:
    with open("./tests/fixtures/files/terraform/tfe_provider_versions.json") as f:
        data = json.load(f)
    yield data


@fixture
def tfe_run_details_json() -> Dict:
    with open("./tests/fixtures/files/terraform/tfe_run_details.json") as f:
        data = json.load(f)
    yield data


@fixture
def tfe_runs_json() -> Dict:
    with open("./tests/fixtures/files/terraform/tfe_runs.json") as f:
        data = json.load(f)
    yield data


@fixture
def tfe_workspace_json() -> Dict:
    with open("./tests/fixtures/files/terraform/tfe_workspace.json") as f:
        data = json.load(f)
    yield data


@fixture
def tfe_workspaces_json() -> Dict:
    with open("./tests/fixtures/files/terraform/tfe_workspaces.json") as f:
        data = json.load(f)
    yield data


@fixture
def tfe_workspace_variable_json() -> Dict:
    with open("./tests/fixtures/files/terraform/tfe_workspace_variable.json") as f:
        data = json.load(f)
    yield data


@fixture
def tfe_workspace_variables_json() -> Dict:
    with open("./tests/fixtures/files/terraform/tfe_workspace_variables.json") as f:
        data = json.load(f)
    yield data
