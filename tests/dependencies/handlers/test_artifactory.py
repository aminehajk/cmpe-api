"""
Test module for ArtifactoryHandler dependencies
"""

from ei.cmpe.cmpe_api.dependencies.handlers import get_artifactory_handler
from ei.cmpe.cmpe_api.handlers import ArtifactoryHandler


def test_get_artifactory_handler(artifactory_connector):
    artifactory_handler_getter = get_artifactory_handler(artifactory_connector=artifactory_connector)
    assert isinstance(next(artifactory_handler_getter), ArtifactoryHandler)
