"""
Module definition of fixtures related to HCL files
"""

from pathlib import Path

from pytest import fixture


@fixture
def hcl_dir(faker, temp_directory):
    """
    Create a fake hlc directories with files :
        - "main.tf"
        - "providers.tf"
        - "variables.tf"
    """
    files = ["main.tf", "providers.tf", "variables.tf"]

    for file in files:
        content = faker.text()
        with open(Path(temp_directory, file), "w") as f:
            f.write(content)

    yield temp_directory
