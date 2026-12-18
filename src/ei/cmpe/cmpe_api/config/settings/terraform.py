"""
Module of definition of TerraformSettings, used for the reading
of Terraform settings values
"""

from pydantic_settings import BaseSettings, JsonConfigSettingsSource, PydanticBaseSettingsSource, SettingsConfigDict

from ei.cmpe.cmpe_api.schemas.terraform.settings import TerraformDetailsBase, TerraformSettingsBase


class TerraformSettings(BaseSettings, TerraformSettingsBase):
    model_config = SettingsConfigDict(extra="ignore")

    def get(self, stage: str) -> TerraformDetailsBase:
        return getattr(self, stage)

    @classmethod
    def settings_customise_sources(
        cls,
        settings_cls: type[BaseSettings],
        init_settings: PydanticBaseSettingsSource,
        env_settings: PydanticBaseSettingsSource,
        dotenv_settings: PydanticBaseSettingsSource,
        file_secret_settings: PydanticBaseSettingsSource,
    ) -> tuple[PydanticBaseSettingsSource, ...]:

        return (
            JsonConfigSettingsSource(
                settings_cls,
                init_settings.init_kwargs["json_file"],
                "utf8",  # type: ignore[attr-defined]
            ),
        )
