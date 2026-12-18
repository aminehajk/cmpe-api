"""
Module of definition of constants used throughout the application
"""

APP_NAME = "CMPE API"

ARTIFACT_NOT_BUILT = "Artifact not built."
ARTIFACT_NOT_FOUND = "Artifact not found."
ARTIFACT_ARCHIVE_NOT_BUILT = "Artifact archive not built."
ARTIFACT_ARCHIVE_NOT_FOUND = "Artifact archive not found."
ARTIFACT_DIRECTORY_NOT_DEFINED = "Artifact directory not defined, yet."
ARTIFACT_DIRECTORY_NOT_FOUND = "Artifact directory not found."
ARTIFACT_FILE_NOT_FOUND = "Artifact file not found."

ARTIFACT_NOT_TESTED_TO_UAT = (
    "The artifact has not been tested in the UAT environment. Please test it in UAT before deploying to production."
)
ARTIFACTORY_URL_NOT_DEFINED = "Artifactory url not defined, yet."

ORGANIZATION_NAME = "ei-cloud"


PLAN_NOT_FOUND = "Plan not found."

PROJECT_ARTIFACT_NOT_BUILT = "Project artifact not built."
PROJECT_PLAN_NOT_DEFINED = "Project plan not defined."

RUN_NOT_FOUND = "Run not found."

WORKSPACE_LOCKED = "TFE workspace is locked. A previous run may not have finished yet."
WORKSPACE_NOT_FOUND = "TFE workspace not found"

PROJECT_NOT_FOUND = "TFE project not found : " + "{tfe_project_name}"


ARTIFACT_REPO_REPOSITORY = "projects" + "/{package_name}" + "/{package_version}"

REPO_URI_TRANSFER_ARTIFACT = "package" + "/{pipeline}" + "/{stage}" + "/{package_name}" + "/{package_version}"
REPO_PIPELINE = "internal-terraform"

ARTIFACTORY_URL = "https://repo.cm-cic.fr/artifactory/"
ARTIFACT_ARTIFACTORY_URL = ARTIFACTORY_URL + REPO_PIPELINE + "-{stage}" + "/{path}"

CA_BUNDLE_PATH = "/etc/pki/tls/certs/ca-bundle.crt"
