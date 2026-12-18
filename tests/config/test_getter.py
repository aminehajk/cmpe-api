"""
Test module of the getters for the app configurations / settings
"""

import json
import os
from typing import Dict

from dotenv import dotenv_values
from pytest import fixture, raises

from ei.cmpe.cmpe_api.config.getter import (
    get_artifactory_settings,
    get_astro_settings,
    get_database_settings,
    get_rhsso_settings,
    get_settings,
    get_terraform_settings,
    get_vault_settings,
)
from ei.cmpe.cmpe_api.config.settings import Environment


@fixture
def clear_env_file():
    os.environ.pop("CONFIG_PATH", None)
    os.environ.pop("ENV_FILE", None)
    yield


@fixture
def expected_env() -> Dict:
    yield dotenv_values("config/.env.test")


@fixture
def expected_terraform_settings() -> Dict[str, Dict[str, str]]:
    with open("config/terraform.test.json", "r") as f:
        data = json.load(f)
    yield data


def test_get_artifactory_settings_empty(clear_get_settings_cache, clear_env_file):
    with raises(Exception):
        get_artifactory_settings()


def test_get_artifactory_settings_with_env(clear_get_settings_cache, init_env_file, expected_env):
    artifactory_settings = get_artifactory_settings()
    assert artifactory_settings.url
    assert artifactory_settings.url == expected_env.get("REPO_URL")
    assert artifactory_settings.app_id == expected_env.get("REPO_APP_ID")
    assert artifactory_settings.app_key == expected_env.get("REPO_APP_KEY")
    assert artifactory_settings.api_token == expected_env.get("REPO_API_TOKEN")


def test_get_astro_settings_empty(clear_get_settings_cache, clear_env_file):
    with raises(Exception):
        get_astro_settings()


def test_get_astro_settings_with_env(clear_get_settings_cache, init_env_file, expected_env):
    astro_settings = get_astro_settings()
    assert astro_settings.url == expected_env.get("ASTRO_URL")


def test_get_rhsso_settings_empty(clear_get_settings_cache, clear_env_file):
    with raises(Exception):
        get_rhsso_settings()


def test_get_rhsso_settings_with_env(clear_get_settings_cache, init_env_file, expected_env):
    rhsso_settings = get_rhsso_settings()
    assert rhsso_settings.url == expected_env.get("RHSSO_URL")


def test_get_database_settings_empty(clear_get_settings_cache, clear_env_file):
    with raises(Exception):
        get_database_settings()


def test_get_database_settings_with_env(clear_get_settings_cache, init_env_file, expected_env):
    database_settings = get_database_settings()
    assert database_settings.name == expected_env.get("DATABASE_NAME", "")
    assert database_settings.host == expected_env["DATABASE_HOST"]
    assert database_settings.port == int(expected_env["DATABASE_PORT"])
    assert database_settings.username == expected_env["DATABASE_USERNAME"]
    assert database_settings.password == expected_env["DATABASE_PASSWORD"]
    assert database_settings.driver == expected_env.get("DATABASE_DRIVER", "mssql+pyodbc")
    assert database_settings.odbc_driver == expected_env.get("DATABASE_ODBC_DRIVER", "ODBC Driver 18 for SQL Server")


def test_get_settings_empty(clear_get_settings_cache, clear_env_file):
    with raises(Exception):
        get_settings()


def test_get_settings_with_env(clear_get_settings_cache, init_env_file, expected_env):
    settings = get_settings()
    assert settings.app_name == "CMPE"
    assert settings.environment == Environment(expected_env["ENVIRONMENT"])
    assert settings.artifactory_settings is not None
    assert settings.astro_settings is not None
    assert settings.database_settings is not None
    assert settings.vault_settings is not None


def test_get_terraform_settings_empty(clear_get_settings_cache, clear_env_file):
    with raises(Exception):
        get_terraform_settings()


def test_get_terraform_settings_with_env(clear_get_settings_cache, expected_terraform_settings):
    terraform_settings = get_terraform_settings()

    assert terraform_settings.SDEV
    assert terraform_settings.SDEV.URL == expected_terraform_settings["SDEV"]["URL"]
    assert terraform_settings.SSIT
    assert terraform_settings.SSIT.URL == expected_terraform_settings["SSIT"]["URL"]
    assert terraform_settings.DSIT
    assert terraform_settings.DSIT.URL == expected_terraform_settings["DSIT"]["URL"]
    assert terraform_settings.SUAT
    assert terraform_settings.SUAT.URL == expected_terraform_settings["SUAT"]["URL"]
    assert terraform_settings.DUAT
    assert terraform_settings.DUAT.URL == expected_terraform_settings["DUAT"]["URL"]
    assert terraform_settings.LUAT
    assert terraform_settings.LUAT.URL == expected_terraform_settings["LUAT"]["URL"]
    assert terraform_settings.SPRD
    assert terraform_settings.SPRD.URL == expected_terraform_settings["SPRD"]["URL"]
    assert terraform_settings.LPRD
    assert terraform_settings.LPRD.URL == expected_terraform_settings["LPRD"]["URL"]


def test_get_vault_settings_empty(clear_get_settings_cache, clear_env_file):
    with raises(Exception):
        get_vault_settings()


def test_get_vault_settings_with_env(clear_get_settings_cache, init_env_file, expected_env):
    vault_settings = get_vault_settings()
    assert vault_settings.auth_method == expected_env["VAULT_AUTH_METHOD"]
    assert vault_settings.url == expected_env["VAULT_URL"]
