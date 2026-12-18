"""
Module of definition of HCLBuilder for the management of HCL files,
merging and handling the files :
    - "main.tf"
    - "providers.tf"
    - "terraform.tfvars"
    - "variables.tf"
"""

import json
import re
from collections import defaultdict
from typing import Any

import hcl2
from loguru import logger
from packaging.specifiers import SpecifierSet
from packaging.version import InvalidVersion, Version

from ei.cmpe.cmpe_api.exceptions import NoVersionArtifactoryException
from ei.cmpe.cmpe_api.lib.artifactory.templater import ArtifactoryProvidersTemplater


class HCLBuilder:
    @classmethod
    def remove_prefix(cls, value: str, prefix: str) -> str:
        value = value.removeprefix(prefix)
        return value

    @classmethod
    def remove_suffix(cls, value: str, suffix: str) -> str:
        if suffix and value.endswith(suffix):
            value = value[: -len(suffix)]
        return value

    @classmethod
    def build_providers_from_providers(cls, providers: list[str]) -> str:
        """
        Use the content of multiple providers.tf file to create a new content while computing
        compatible version and more
        :param providers: list of providers to merge
        :raises NoVersionArtifactoryVersion: if compatibility issue is detected
        :return: the new providers file created
        """
        # Compute compatible required and local providers
        required_providers, local_providers = cls.get_required_and_local_providers_from_providers(providers)
        # Using Jinja2 render a providers.tf files
        providers_tf = ArtifactoryProvidersTemplater().render(
            required_providers=required_providers, local_providers=local_providers
        )
        return providers_tf

    @classmethod
    def build_main_tf(
        cls, module_archive_name: str, service_name: str, main_content: str, module_version: str | None = None
    ) -> str:
        """
        Use the content of a main.tf file to create a new content after
        replacing a few values.

        Target:
        module "X" {
            source  = "<base-url>"
            version = "<x.y.z>"
            ...
        }

        :param module_archive_name: current value used as "source" (today: artifactory URL)
        :param service_name: name of the service (module name)
        :param main_content: content of a "main.tf" file to modify
        :param module_version: service.version (recommended)
        :return: the new content to use
        """
        logger.debug(
            f"create main.tf with : service name: {service_name} main content:'{main_content}' module_version:{module_version} "
        )
        # ---- 1) Determine source base + version ----
        archive_url = (module_archive_name or "").rstrip("/")
        ver = module_version or ""

        # If module_version is known, strip "/<ver>.(zip|tgz|tar.gz)" from URL
        if ver:
            escaped_ver = re.escape(ver)
            archive_url = re.sub(rf"/{escaped_ver}(?:\.zip|\.tgz|\.tar\.gz)$", "", archive_url)
        else:
            # Fallback: strip any "/<something>.(zip|tgz|tar.gz)" and keep no version
            archive_url = re.sub(r"/[^/]+(?:\.zip|\.tgz|\.tar\.gz)$", "", archive_url)

        logger.debug(f"archive_url: {archive_url}")

        # ---- 2) Replace base URL ----
        base_url_patterns = [
            r"https://repo-si.cm-cic.fr/artifactory/internal-terraform-prd/",
            r"https://repo-ii.cm-cic.fr/artifactory/internal-terraform-prd/",
            r"https://repos.cm-cic.fr/artifactory/internal-terraform-prd/",
            r"https://repo.cm-cic.fr/artifactory/internal-terraform-prd/",
        ]
        new_base_url = "warp-terraform.cloud.cm-cic.fr/"

        for pattern in base_url_patterns:
            if re.match(pattern, archive_url):
                archive_url = re.sub(pattern, new_base_url, archive_url)
                break

        source_base = archive_url

        # ---- 3) Replace source line in template ----
        module_source = re.findall(r"source += .+", main_content)
        main_file = main_content
        if module_source:
            main_file = main_file.replace(module_source[0], f'source  = "{source_base}"')
        else:
            # If template has no source line, insert it after module header
            main_file = re.sub(
                r'(module\s+".+"\s*{)',
                rf'\1\n  source  = "{source_base}"',
                main_file,
                count=1,
            )

        # ---- 4) Ensure version line is present (replace if exists, insert if not) ----
        # Remove any existing version lines (we will inject the correct one)
        main_file = re.sub(r'\s*version\s*=\s*".*"\s*', "", main_file)

        if ver:
            # Insert version just after source line
            # Works even if there are multiple module blocks (we only want the first module)
            main_file = re.sub(
                r'(source\s*=\s*".*"\s*)',
                rf'\1  version = "{ver}"\n  ',
                main_file,
                count=1,
            )

        # ---- 5) Replace module name ----
        main_file = re.sub(r"module .+ {", f'module "{service_name}" {{', main_file)

        # ---- 6) Replace var references  ----
        def repl(m):
            var_name = m.group(2)
            return f"var.{service_name}-{var_name}"

        main_file = re.sub(r"(var\.(\S*))", repl, main_file)

        logger.debug(f"main_file:{main_file}")
        return main_file

    @classmethod
    def build_providers_tf(cls, providers: list[str]) -> str:
        """
        Use the content of a list of providers.tf files to create a new
        content after replacing a few values
        :param providers: list of providers
        :raises NoVersionArtifactoryVersion: if any version compatibility issue is detected
        :return: the new content to use
        """
        logger.debug(f"create providers.tf with : '{providers}'")
        provider_template = cls.build_providers_from_providers(providers) if len(providers) > 1 else providers[0]

        # TODO Replace variables by their new names
        return provider_template

    @classmethod
    def build_variables_tf(cls, service_name: str, variables_content: str) -> str:
        """
        Use the content of a variables.tf file to create a new content after
        replacing a few values
        :param service_name: name of the service
        :param variables_content: content of a "variables.tf" file to modify
        :return: the new content to use
        """

        # Replace the variable definition
        def repl_def(m):
            var_name = m.group(1)
            return f'variable "{service_name}-{var_name}" {{'

        # variable_key = build_variable_key(service_name, key)
        variables_content = re.sub(r"variable\s+\"?(([a-zA-Z]|\d|_|-)*)\"?\s?{", repl_def, variables_content)

        # Replace the variable usage
        def repl_var(m):
            var_name = m.group(2)
            return f"var.{service_name}-{var_name}"

        variables_content = re.sub(r"(var\.(\S*))", repl_var, variables_content)

        return variables_content

    @classmethod
    def create_tfvars(cls, variables: dict[str, Any]) -> str:
        """
        Create the content of a future "terraform.tfvars"
        :param variables: dictionary of variables and theirs values
        :return: the content of a "terraform.tfvars"
        """
        tfvars_content = ""
        for variable, value in variables.items():
            logger.debug(f"variable: {variable}")
            logger.debug(f"value: {value}")
            if isinstance(value, str):
                value = f'"{value}"'
            elif isinstance(value, (dict, list)):
                value = json.dumps(value, indent=2)
            tfvars_content += f"{variable} \t = \t {value} \n"
        return tfvars_content

    @classmethod
    def get_compatible_version(cls, str_versions: list[str]) -> str | None:
        """
        Try to get a compatible version, from a list of version and constraint
        :param str_versions:
        :return: the compatible version
        """
        combined_spec = None
        specifiers = []
        versions = []

        # Parsing strings
        for str_version in str_versions:
            version = cls.parse_specifier_or_version(str_version)
            if isinstance(version, SpecifierSet):
                specifiers.append(version)
            if isinstance(version, Version):
                versions.append(version)

        # If specifiers, combine the specifiers
        if specifiers:
            combined_spec = specifiers[0]
            for specifier in specifiers:
                combined_spec &= specifier

        # If specifiers, check compatible version
        if combined_spec and versions:
            # Check compatibility by highest version
            versions = sorted(versions, reverse=True)
            versions = list(combined_spec.filter(versions))
        elif combined_spec and not versions:
            # If specifiers but no versions, return combined spec
            return str(combined_spec)

        if not versions:
            raise NoVersionArtifactoryException()

        # Get max compatible versions
        return str(max(versions))

    @classmethod
    def get_required_and_local_providers_from_providers(
        cls, str_providers: list[str]
    ) -> tuple[dict[str, dict[str, Any]], dict[str, dict[str, Any]]]:
        """
        Use the content of multiple providers.tf file to create compatible required providers and
        local providers, mainly to create a new providers.tf file
        :param str_providers: list of providers to merge
        :raises NoVersionArtifactoryVersion: if compatibility issue is detected
        :return: a tuple of the compatible required providers and local providers from multiple providers sources
        """
        providers = []
        required_providers_2_versions = defaultdict(list)
        local_providers = []
        local_provider_2_value: dict[str, dict[str, Any]] = defaultdict(dict)
        required_provider_2_version = {}
        final_required_providers = {}

        for str_provider in str_providers:
            provider = hcl2.loads(str_provider)

            required_providers = provider["terraform"][0]["required_providers"][0]
            for required_provider_name, required_provider_value in required_providers.items():
                version = required_provider_value.get("version").replace("~>", "~=")

                required_providers_2_versions[required_provider_name].append(version)
                providers.append((required_provider_name, required_provider_value))

            if "provider" in provider:
                local_providers.extend(provider.get("provider", []))

        # For each provider, keep a compatible version
        for provider, versions in required_providers_2_versions.items():
            required_provider_2_version[provider] = cls.get_compatible_version(versions)

        # Keep only compatible required provider
        for provider, version in required_provider_2_version.items():
            for element in providers:
                element_name = element[0]  # Name of the provider
                element_version = element[1]["version"]

                if (provider == element_name and version != element_version) or (
                    provider == element_name and version == element_version
                ):
                    # providers.remove(element)  # Remove any duplicate before inserting in provider file
                    final_required_providers[element_name] = element[1]

        # Keep only unique local_provider
        for local_provider in local_providers:
            local_provider_name = next(iter(local_provider.keys()))
            local_provider_value = next(iter(local_provider.values()))

            local_provider_2_value[local_provider_name].update(local_provider_value)

        return final_required_providers, local_provider_2_value

    @classmethod
    def parse_specifier_or_version(cls, value: str) -> SpecifierSet | Version:
        """
        Parse a string to a packaging SpecifierSet or Version
        :param value: string to parse
        :raises InvalidSpecifier: if the entry value is not a Version, nor a SpecifierSet
        :return: a SpecifierSet or a Version
        """
        try:
            return Version(value)
        except InvalidVersion:
            return SpecifierSet(value)
