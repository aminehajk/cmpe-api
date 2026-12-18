"""
Module of definition of Pydantic schema for reading settings
"""

from pydantic import AnyUrl, BaseModel, Field

from ei.cmpe.cmpe_api.config.settings import Environment


class DatabaseBase(BaseModel):
    name: str = Field(description="Name of the database")
    host: str = Field(description="Host of the database")


class UrlBase(BaseModel):
    url: AnyUrl


class SettingsBase(BaseModel):
    """
    Schema model describing a Deployment with attributes :
        - project_id : Id of the project
    """

    app_name: str = Field(description="Name of the application")
    environment: Environment = Field(description="Environment of the application")
    database: DatabaseBase = Field(alias="database_settings", description="Settings of the database")
    artifactory_url: UrlBase = Field(alias="artifactory_settings", description="Settings of Artifactory")
    astro_url: UrlBase = Field(alias="astro_settings", description="Settings of Astro")
    vault_url: UrlBase = Field(alias="vault_settings", description="Settings of Vault")
