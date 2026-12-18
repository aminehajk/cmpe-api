"""
Test module of HCLBuilder
"""

import re

from packaging.specifiers import InvalidSpecifier, SpecifierSet
from packaging.version import Version
from pytest import fail, raises

from ei.cmpe.cmpe_api.exceptions import NoVersionArtifactoryException
from ei.cmpe.cmpe_api.lib.hcl.builder import HCLBuilder


class TestHCLBuilder:
    def test_remove_prefix(self):
        fake_link = "http://link.com"
        prefix = "http://"

        result = HCLBuilder.remove_prefix(fake_link, prefix)
        assert result == "link.com"

    def test_remove_suffix(self):
        fake_link = "link.com"
        suffix = ".com"

        result = HCLBuilder.remove_suffix(fake_link, suffix)
        assert result == "link"

    # @mark.skip(reason="To test when we understand what need to be done and what has been done")
    def test_build_file_with_providers_failure(self, providers_tf_1, providers_tf_2):
        providers = [providers_tf_1, providers_tf_2]
        with raises(NoVersionArtifactoryException):
            HCLBuilder.build_providers_from_providers(providers=providers)

    def test_build_file_with_providers_success(self, providers_tf):
        providers = [providers_tf]
        try:
            providers = HCLBuilder.build_providers_from_providers(providers=providers)
        except Exception as e:
            fail(f"Unexpected exception : {e}")
        assert providers

    def test_build_main_tf(self, faker, main_tf):
        module_archive_name = faker.word()
        service_name = faker.word()

        new_main_tf = HCLBuilder.build_main_tf(
            module_archive_name=module_archive_name, service_name=service_name, main_content=main_tf
        )

        assert "rhel8-1-count" in new_main_tf
        assert "rhel8-1-environment" in new_main_tf

    def test_build_providers_tf(self, faker, providers_tf):
        try:
            content = HCLBuilder.build_providers_tf(providers=[providers_tf, providers_tf])
        except Exception as e:
            fail(f"Unexpected exception : {e}")
        assert content

    def test_build_variables_tf(self, faker, variables_tf):
        reference = faker.word()

        count_variable = len(re.findall(r"variable\s+(\S*)\s?{", variables_tf))

        new_variables_tf = HCLBuilder.build_variables_tf(service_name=reference, variables_content=variables_tf)
        count_expected_variables = len(re.findall(f'variable\\s+"?{reference}\\S*\\s?{{', new_variables_tf))

        assert new_variables_tf
        assert count_variable == count_expected_variables

    def test_create_tfvars(self, faker):
        variables = faker.pydict(nb_elements=faker.random_int(min=1, max=25), value_types=[str])

        terraform_tfvars = HCLBuilder.create_tfvars(variables)
        assert terraform_tfvars

    def test_get_compatible_version_success_1(self):
        versions = ["~= 2.0", "2.0.5", "1.0", "<= 2.1", "2.1.0"]

        version = HCLBuilder.get_compatible_version(versions)
        assert version == "2.1.0"

    def test_get_compatible_version_success_2(self):
        versions = ["1.0", "1.5", "2.0", "3.0"]

        version = HCLBuilder.get_compatible_version(versions)
        assert version == "3.0"

    def test_get_compatible_version_fail(self):
        versions = ["~= 2.0", "3.0", "1.0", "<= 2.1", "2.1.5"]

        with raises(NoVersionArtifactoryException):
            HCLBuilder.get_compatible_version(versions)

    def test_get_required_and_local_providers_from_providers_1(self, providers_tf):
        providers = [providers_tf]
        required_providers, local_providers = HCLBuilder.get_required_and_local_providers_from_providers(
            str_providers=providers
        )
        assert len(required_providers) == 2
        assert len(local_providers) == 1

    def test_get_required_and_local_providers_from_providers_2(self, providers_tf_2, providers_tf_3):
        providers = [providers_tf_2, providers_tf_3]
        required_providers, local_providers = HCLBuilder.get_required_and_local_providers_from_providers(
            str_providers=providers
        )
        assert len(required_providers) == 2
        assert len(local_providers) == 1

    def test_parse_specifier_or_version_fail(self):
        with raises(InvalidSpecifier):
            HCLBuilder.parse_specifier_or_version("~> 1.0")

    def test_parse_specifier_or_version_specifier(self):
        specifier = HCLBuilder.parse_specifier_or_version("<= 1.0")
        assert isinstance(specifier, SpecifierSet)

    def test_parse_specifier_or_version_version(self):
        version = HCLBuilder.parse_specifier_or_version("1.0")
        assert isinstance(version, Version)
