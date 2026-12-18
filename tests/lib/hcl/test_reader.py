"""
Test module of HCLReader
"""

import tempfile
from pathlib import Path

from pytest import fixture

from ei.cmpe.cmpe_api.lib.hcl.reader import HCLReader, parse_terraform_type


class TestHCLReader:
    @fixture
    def directory_with_hcl_files(self, variables_tf) -> str:
        directory = tempfile.mkdtemp()
        with open(Path(directory, "variables.tf"), "w") as f:
            f.write(variables_tf)
        yield directory

    def test_read_file(self, variables_path):
        hcl_content = HCLReader.read_file(variables_path)
        assert hcl_content

    def test_read_variables_tf(self, directory_with_hcl_files):
        variables_tf = HCLReader.read_variables_tf(directory_with_hcl_files)
        assert variables_tf


class TestParseTerraformType:
    # --- Scalar types ---

    def test_string_type(self):
        base_type, typedetail = parse_terraform_type("string")
        assert base_type == "string"
        assert typedetail is None

    def test_number_type(self):
        base_type, typedetail = parse_terraform_type("number")
        assert base_type == "number"
        assert typedetail is None

    def test_bool_type(self):
        base_type, typedetail = parse_terraform_type("bool")
        assert base_type == "bool"
        assert typedetail is None

    def test_unknown_type_returned_as_is(self):
        base_type, typedetail = parse_terraform_type("any")
        assert base_type == "any"
        assert typedetail is None

    # --- List types ---

    def test_list_of_string(self):
        base_type, typedetail = parse_terraform_type("${list(string)}")
        assert base_type == "list"
        assert typedetail == "string"

    def test_list_of_number(self):
        base_type, typedetail = parse_terraform_type("${list(number)}")
        assert base_type == "list"
        assert typedetail == "number"

    def test_list_of_object(self):
        base_type, typedetail = parse_terraform_type('${list(object({"key": "string", "value": "string"}))}')
        assert base_type == "list"
        assert typedetail == 'object({"key": "string", "value": "string"})'

    # --- Object types ---

    def test_object_type(self):
        base_type, typedetail = parse_terraform_type(
            '${object({"app_team": "string", "app_robin": "string", "iac_project_name": "string"})}'
        )
        assert base_type == "object"
        assert typedetail == '{"app_team": "string", "app_robin": "string", "iac_project_name": "string"}'

    # --- Edge cases ---

    def test_leading_and_trailing_whitespace(self):
        base_type, typedetail = parse_terraform_type("  string  ")
        assert base_type == "string"
        assert typedetail is None
