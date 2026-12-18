from pydantic_settings import BaseSettings, SettingsConfigDict


class VaultSettings(BaseSettings):
    auth_method: str = ""
    url: str = ""

    model_config = SettingsConfigDict(env_prefix="vault_", extra="ignore")
