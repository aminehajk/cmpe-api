"""
Module of Artifact related file fixtures
"""

from os import PathLike
from pathlib import Path

from pytest import fixture


@fixture
def artifact_path() -> PathLike:
    """
    Path to the artifactory archive example with "providers.tf" file
    """
    yield Path("./tests/fixtures/files/artifact/artifact.tar.gz")
