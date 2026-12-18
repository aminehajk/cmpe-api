"""
Module of definition of HCLWriter for the writing of specific HCL files :
    - "main.tf"
    - "providers.tf"
    - "terraform.tfvars"
    - "variables.tf"
"""

from os import PathLike
from pathlib import Path

from loguru import logger


class HCLWriter:
    @classmethod
    def write_file(cls, file_path: str | PathLike, content: str):
        logger.debug(f"file_path:{file_path} content:{content}")
        Path(file_path).write_text(content, encoding="utf-8")

        return file_path

    @classmethod
    def write_main_tf(cls, directory_path: str | PathLike, main_content: str):
        file_name = "main.tf"
        file_path = Path(directory_path, file_name)
        return cls.write_file(file_path=file_path, content=main_content)

    @classmethod
    def write_providers_tf(cls, directory_path: str | PathLike, providers_content: str):
        file_name = "providers.tf"
        file_path = Path(directory_path, file_name)
        return cls.write_file(file_path=file_path, content=providers_content)

    @classmethod
    def write_variables_tf(cls, directory_path: str | PathLike, variables_content: str):
        file_name = "variables.tf"
        file_path = Path(directory_path, file_name)
        return cls.write_file(file_path=file_path, content=variables_content)

    @classmethod
    def write_tfvars(cls, directory_path: str | PathLike, tfvars_content: str, suffix=None):
        file_name = "terraform.tfvars"
        if suffix:
            file_name = f"terraform.{suffix}.tfvars"
        file_path = Path(directory_path, file_name)
        return cls.write_file(file_path=file_path, content=tfvars_content)
