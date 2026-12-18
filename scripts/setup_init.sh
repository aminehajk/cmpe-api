#!/bin/sh

# This script installs and configures PDM, then installs dependencies with PDM.
set -ev

PDM_VERSION_CONSTRAINT=">=2.25.9"

# Install PDM
python3.12 -m pip install --upgrade "pdm$PDM_VERSION_CONSTRAINT" --index https://repo.cm-cic.fr/artifactory/api/pypi/all-pypi-dev/simple/ --no-cache-dir --disable-pip-version-check

# Configure PDM
pdm config check_update false
pdm config pypi.ca_certs "/etc/pki/tls/certs/ca-bundle.crt"
pdm config pypi.url "https://repo.cm-cic.fr/artifactory/api/pypi/all-pypi-dev/simple/"

# Install dependencies with PDM
pdm install "$@"
