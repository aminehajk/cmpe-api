"""
Module of Artifactory related file fixtures
"""

from io import BytesIO
from os import PathLike
from pathlib import Path
from typing import BinaryIO

from pytest import fixture


@fixture
def archive_path_1() -> PathLike:
    """
    Path to the artifactory archive example with "providers.tf" file
    """
    yield Path("./tests/fixtures/files/artifactory/artifactory_example_1.tar.gz")


@fixture
def archive_path_2() -> PathLike:
    """
    Path to the artifactory archive example with "provider.tf" file
    """
    yield Path("./tests/fixtures/files/artifactory/artifactory_example_2.tar.gz")


@fixture
def archive_path_3() -> PathLike:
    """
    Path to the artifactory .zip archive example with "providers.tf" file
    """
    yield Path("./tests/fixtures/files/artifactory/artifactory_example_3.zip")


@fixture
def archive_bytes(archive_path_1) -> BinaryIO:
    with open(archive_path_1, "rb") as f:
        data = BytesIO(f.read())
    yield data


@fixture
def main_path() -> str:
    yield "./tests/fixtures/files/artifactory/main.tf"


@fixture
def main_tf(main_path) -> str:
    with open(main_path) as f:
        data = f.read()
    yield data


@fixture
def providers_path() -> str:
    yield "./tests/fixtures/files/artifactory/providers.tf"


@fixture
def providers_tf(providers_path) -> str:
    with open(providers_path) as f:
        data = f.read()
    yield data


@fixture
def providers_tf_1() -> str:
    with open("./tests/fixtures/files/artifactory/providers/providers_1.tf") as f:
        data = f.read()
    yield data


@fixture
def providers_tf_2() -> str:
    with open("./tests/fixtures/files/artifactory/providers/providers_2.tf") as f:
        data = f.read()
    yield data


@fixture
def providers_tf_3() -> str:
    with open("./tests/fixtures/files/artifactory/providers/providers_3.tf") as f:
        data = f.read()
    yield data


@fixture
def variables_path() -> str:
    yield "./tests/fixtures/files/artifactory/variables.tf"


@fixture
def variables_tf(variables_path) -> str:
    with open(variables_path) as f:
        data = f.read()
    yield data


@fixture
def variables_tf_1() -> str:
    with open("./tests/fixtures/files/artifactory/variables/variables_1.tf") as f:
        data = f.read()
    yield data
