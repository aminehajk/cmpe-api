"""
Module of dependencies for the Artifactory Handler
"""

from collections.abc import Generator
from typing import Annotated

from fastapi import Depends

from ei.cmpe.cmpe_api.dependencies.connectors import get_artifactory_connector
from ei.cmpe.cmpe_api.handlers import ArtifactoryHandler
from ei.cmpe.cmpe_api.lib import ArtifactoryConnector


def get_artifactory_handler(
    artifactory_connector: Annotated[ArtifactoryConnector, Depends(get_artifactory_connector)],
) -> Generator[ArtifactoryHandler, None, None]:
    yield ArtifactoryHandler(artifactory_connector=artifactory_connector)
