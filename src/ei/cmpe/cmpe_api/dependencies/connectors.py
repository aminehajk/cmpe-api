"""
Module for declaring connectors dependencies
"""

from collections.abc import Generator

from ei.cmpe.cmpe_api.lib import ArtifactoryConnector, AstroConnector, Vault


def get_artifactory_connector() -> Generator[ArtifactoryConnector, None, None]:
    yield ArtifactoryConnector()


def get_astro_connector() -> Generator[AstroConnector, None, None]:
    yield AstroConnector()


def get_vault() -> Generator[Vault, None, None]:
    yield Vault()
