"""
Test module of HCLWriter
"""

from pathlib import Path

from ei.cmpe.cmpe_api.lib.hcl.writer import HCLWriter


class TestHCLWriter:
    def test_write_file(self, faker, temp_directory):
        file_name = faker.file_name()
        file_content = faker.text()

        file_path = Path(temp_directory, file_name)
        output_file_path = HCLWriter.write_file(file_path=file_path, content=file_content)
        assert file_path == output_file_path
        with open(output_file_path, "r") as f:
            content = f.read()
        assert content == file_content

    def test_write_main_tf(self, faker, temp_directory):
        file_content = faker.text()
        path = HCLWriter.write_main_tf(temp_directory, file_content)
        assert "main.tf" in str(path)
        assert Path(path).exists()
        with open(path, "r") as f:
            content = f.read()
        assert file_content == content

    def test_write_providers_tf(self, faker, temp_directory):
        file_content = faker.text()
        path = HCLWriter.write_providers_tf(temp_directory, file_content)
        assert "providers.tf" in str(path)
        assert Path(path).exists()
        with open(path, "r") as f:
            content = f.read()
        assert file_content == content

    def test_write_variables_tf(self, faker, temp_directory):
        file_content = faker.text()
        path = HCLWriter.write_variables_tf(temp_directory, file_content)
        assert "variables.tf" in str(path)
        assert Path(path).exists()
        with open(path, "r") as f:
            content = f.read()
        assert file_content == content

    def test_write_tfvars(self, faker, temp_directory):
        file_content = faker.text()
        path = HCLWriter.write_tfvars(temp_directory, file_content)
        assert "terraform.tfvars" in str(path)
        assert Path(path).exists()
        with open(path, "r") as f:
            content = f.read()
        assert file_content == content

    def test_write_tfvars_suffix(self, faker, temp_directory):
        file_content = faker.text()
        suffix = "auto"  # suffix = faker.word() if tfvars file name change to .stage.tfvars
        path = HCLWriter.write_tfvars(directory_path=temp_directory, tfvars_content=file_content, suffix=suffix)
        assert f"terraform.{suffix}.tfvars" in str(path)
        assert Path(path).exists()
        with open(path, "r") as f:
            content = f.read()
        assert file_content == content
