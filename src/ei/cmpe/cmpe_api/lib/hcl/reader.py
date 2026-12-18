"""
Module of definition of HCLWriter for the reading of specific HCL files :
    - "main.tf"
    - "providers.tf"
    - "terraform.tfvars"
    - "variables.tf"
"""

from os import PathLike
from pathlib import Path

import hcl2


def parse_terraform_type(type_str: str) -> tuple[str, str | None]:
    """
    Parse à Terraform type string into a simple base type and an optionnal detail.

    The hcl2 library serializes complex terraform types as string with a
    ``${...} wrapper (e.g. ``${list(string)}``). This function stripe that
    wrapper and splits the result into:
    - ``base_type`` : one of ``"string"``, ``"number"``, ``"bool"``, ``"list"``
      or ``"object"`` (the simple, human-readable type name)
    - ``typedetail``: the inner content for compound types, or ``None``   for scalar types

    Examples:
        parse_terraform_type("string")
        # → ("string", None)

        parse_terraform_type("${list(string)}")
        # → ("list", "string")

        parse_terraform_type('${list(object({"key": "string", "value": "string"}))}')
        # → ("list", 'object({"key": "string", "value": "string"})')

        parse_terraform_type('${object({"app_team": "string", "iac_project_name": "string"})}')
        # → ("object", '{"app_team": "string", "iac_project_name": "string"}')
    """
    s = type_str.strip()
    # Remove ${...} wrapper produced by hcl2 for expression types
    if s.startswith("${") and s.endswith("}"):
        s = s[2:-1]
    if s.startswith("list(") and s.endswith(")"):
        return "list", s[5:-1]
    if s.startswith("object(") and s.endswith(")"):
        return "object", s[7:-1]
    return s, None


class HCLReader:
    @classmethod
    def read_file(cls, file_path: str | PathLike) -> dict:
        with open(file_path, encoding="utf-8") as f:
            file_hcl2 = hcl2.load(f)
        return file_hcl2

    @classmethod
    def read_variables_tf(cls, directory_path: str | PathLike) -> dict:
        file_name = "variables.tf"
        file_path = Path(directory_path, file_name)
        return cls.read_file(file_path)
