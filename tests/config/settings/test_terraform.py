"""
Test module of TerraformSettings
"""

from pytest import raises


class TestTerraformSettings:
    def test_get(self, terraform_settings):
        terraform_stage = terraform_settings.get("SDEV")
        assert terraform_stage.URL is not None

    def test_get_unknown(self, terraform_settings):
        with raises(AttributeError):
            _ = terraform_settings.get("MON_ENVIRONNEMENT")
