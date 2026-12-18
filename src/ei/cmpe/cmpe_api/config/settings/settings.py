from pydantic_settings import BaseSettings, SettingsConfigDict

from ei.cmpe.cmpe_api.config.settings.artifactory import ArtifactorySettings
from ei.cmpe.cmpe_api.config.settings.astro import AstroSettings
from ei.cmpe.cmpe_api.config.settings.database import DatabaseSettings
from ei.cmpe.cmpe_api.config.settings.environment import Environment
from ei.cmpe.cmpe_api.config.settings.rhbk import RhbkSettings
from ei.cmpe.cmpe_api.config.settings.rhsso import RhssoSettings
from ei.cmpe.cmpe_api.config.settings.vault import VaultSettings
from ei.cmpe.cmpe_api.static import APP_NAME


class Settings(BaseSettings):
    app_name: str = APP_NAME

    environment: Environment | None = Environment.LOCAL
    artifactory_settings: ArtifactorySettings
    astro_settings: AstroSettings
    database_settings: DatabaseSettings
    vault_settings: VaultSettings
    rhsso_settings: RhssoSettings
    rhbk_settings: RhbkSettings

    model_config = SettingsConfigDict(env_file=None, extra="ignore")

    def __init__(self, *args, **kwargs):
        env_file = kwargs.get("_env_file")
        kwargs["artifactory_settings"] = ArtifactorySettings()
        kwargs["astro_settings"] = AstroSettings()
        kwargs["database_settings"] = DatabaseSettings()
        kwargs["vault_settings"] = VaultSettings()
        kwargs["rhsso_settings"] = RhssoSettings()
        kwargs["rhbk_settings"] = RhbkSettings()
        super().__init__(*args, **kwargs)
