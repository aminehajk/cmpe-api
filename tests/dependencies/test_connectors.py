"""
Test module for connectors related dependencies
"""

from ei.cmpe.cmpe_api.dependencies.connectors import get_artifactory_connector, get_astro_connector, get_vault
from ei.cmpe.cmpe_api.lib import ArtifactoryConnector, AstroConnector, Vault


def test_get_artifactory_connector(clear_get_settings_cache, init_env_file):
    artifactory_connector = get_artifactory_connector()
    assert isinstance(next(artifactory_connector), ArtifactoryConnector)


def test_get_astro_connector():
    astro_connector = get_astro_connector()
    assert isinstance(next(astro_connector), AstroConnector)


def test_get_vault():
    vault = get_vault()
    assert isinstance(next(vault), Vault)
