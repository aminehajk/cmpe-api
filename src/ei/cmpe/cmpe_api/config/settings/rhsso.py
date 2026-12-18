"""
Module to handle the settings of RHSSO
"""

from pydantic_settings import BaseSettings, SettingsConfigDict


class RhssoSettings(BaseSettings):
    """
    RhssoSettings contains the configuration for accessing and using RHSSO.

    `url` is required as it is used as RHSSO is used to validate an authentication
    """

    url: str

    model_config = SettingsConfigDict(env_prefix="rhsso_", extra="ignore")
