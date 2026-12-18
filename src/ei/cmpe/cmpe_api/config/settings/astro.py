"""
Module to handle the settings of Astro
"""

from pydantic_settings import BaseSettings, SettingsConfigDict


class AstroSettings(BaseSettings):
    """
    AstroSettings contains the configuration for accessing and using Astro.
    The attributes are the following :
    - `url` : required, that will be used as a base to the astro query

    `url` is required as it is used as Astro is used as a "security" call
    """

    url: str
    aapi_scope: str  # The Universal Service Name (USN) required for AAPI authentication

    model_config = SettingsConfigDict(env_prefix="astro_", extra="ignore")
