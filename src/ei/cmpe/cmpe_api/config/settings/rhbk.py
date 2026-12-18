"""
Module to handle the settings of RHBK
"""

from pydantic_settings import BaseSettings, SettingsConfigDict


class RhbkSettings(BaseSettings):
    """
    RhbkSettings contains the configuration for accessing and using RHBK.
    `url` is required as it is used as RHBK is used to validate an authentication
    """

    url: str

    @property
    def services_url(self) -> str:
        """
        Computes the URL for the 'SERVICES' realm from the base URL.
        Expects `url` to be something like: https://rhbk.r-rsso.idp..../realms/APPS
        Returns: https://rhbk.r-rsso.idp..../realms/SERVICES
        """
        # We replace the last path segment (realms/APPS) with (realms/SERVICES)
        # This assumes the structure /auth/realms/{REALM_NAME} is consistent
        return self.url.replace("/realms/APPS", "/realms/SERVICES")

    model_config = SettingsConfigDict(env_prefix="rhbk_", extra="ignore")
