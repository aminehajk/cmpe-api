"""
Module for the definition of the Pydantic schema for the
Terraform settings
"""

from pydantic import BaseModel


class TerraformDetailsBase(BaseModel):
    URL: str | None


class TerraformSettingsBase(BaseModel):
    SDEV: TerraformDetailsBase
    SSIT: TerraformDetailsBase
    DSIT: TerraformDetailsBase
    LUAT: TerraformDetailsBase
    SUAT: TerraformDetailsBase
    DUAT: TerraformDetailsBase
    SPRD: TerraformDetailsBase
    LPRD: TerraformDetailsBase
