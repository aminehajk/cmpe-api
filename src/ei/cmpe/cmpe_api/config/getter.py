"""
Module getter for the various settings of the application
"""

from functools import lru_cache
from os import getenv
from pathlib import Path

from dotenv import load_dotenv

from ei.cmpe.cmpe_api.config.settings import (
    ArtifactorySettings,
    AstroSettings,
    DatabaseSettings,
    RhbkSettings,
    RhssoSettings,
    Settings,
    TerraformSettings,
    VaultSettings,
)


@lru_cache
def get_artifactory_settings() -> ArtifactorySettings:
    return get_settings().artifactory_settings


@lru_cache
def get_astro_settings() -> AstroSettings:
    return get_settings().astro_settings


@lru_cache
def get_rhsso_settings() -> RhssoSettings:
    return get_settings().rhsso_settings


@lru_cache
def get_rhbk_settings() -> RhbkSettings:
    return get_settings().rhbk_settings


@lru_cache
def get_database_settings() -> DatabaseSettings:
    return get_settings().database_settings


@lru_cache
def get_settings() -> Settings:
    """
    Load the settings from the path of an .env file fetched from the
    environment variables
    :return: a complete settings (artifactory, astro, database, security, terraform and vault...)
    """
    env_directory = getenv("CONFIG_PATH")
    if not env_directory:
        raise Exception(
            'Please specify "CONFIG_PATH" env variable : path to the directory containing the application configuration'
        )
    env_file = getenv("ENV_FILE", ".env")
    env_path = Path(env_directory, env_file)

    load_dotenv(env_path, override=False)
    return Settings()


@lru_cache
def get_terraform_settings() -> TerraformSettings:
    """
    Load a json file used for terraform settings of the application
    :return: a TerraformSettings either with default values, or with file values
    """
    config_directory = getenv("CONFIG_PATH", "")
    terraform_file = getenv("TERRAFORM_FILE", "terraform.json")
    terraform_path = Path(config_directory, terraform_file)

    return TerraformSettings(json_file=terraform_path)  # type: ignore[call-arg]


@lru_cache
def get_vault_settings() -> VaultSettings:
    return get_settings().vault_settings
