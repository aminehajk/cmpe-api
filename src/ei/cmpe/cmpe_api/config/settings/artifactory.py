from pydantic_settings import BaseSettings, SettingsConfigDict


class ArtifactorySettings(BaseSettings):
    url: str = ""
    app_id: str = ""
    app_key: str = ""
    api_token: str = ""

    model_config = SettingsConfigDict(env_prefix="repo_", extra="ignore")
