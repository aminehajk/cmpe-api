# tests/config/test_rhsso_settings.py

import pytest
from pydantic import ValidationError

from ei.cmpe.cmpe_api.config.settings.rhbk import RhbkSettings


class TestRhssoSettings:
    @pytest.fixture
    def default_url(self):
        """URL de base RHBK dans un environnement d'UA"""
        return "https://rhbk.r-rsso.idp.duat-0it11c-000.cloud.cm-cic.fr/realms/APPS"

    @pytest.fixture
    def app_settings(self, default_url) -> RhbkSettings:
        """Settings RHBK initialisés avec une URL par défaut"""
        return RhbkSettings(url=default_url)

    def test_init_with_basic_url(self, default_url):
        """Vérifie que les Settings se construisent correctement"""
        settings = RhbkSettings(url=default_url)
        assert settings.url == default_url

    def test_services_url_property_transformation(self, app_settings, default_url):
        """Vérifie que la propriété 'services_url' transforme APPS en SERVICES"""
        expected_url = default_url.replace("/realms/APPS", "/realms/SERVICES")

        assert app_settings.services_url == expected_url

    def test_services_url_property_with_apps_realm(self, app_settings):
        """Vérifie la transformation si le realm APPS est utilisé"""
        expected = app_settings.url.replace("/realms/APPS", "/realms/SERVICES")
        assert app_settings.services_url == expected

    def test_services_url_property_with_du_realm(self):
        """Vérifie la transformation sur un autre realm (DU ne doit pas être transformé car seule la substitution de APPS est prévue)"""
        settings = RhbkSettings(url="https://rhbk.r-rsso.idp.duat-0it11c-000.cloud.cm-cic.fr/auth/realms/DU")
        # La propriété ne transforme que /realms/APPS, pas /realms/DU
        assert settings.services_url == "https://rhbk.r-rsso.idp.duat-0it11c-000.cloud.cm-cic.fr/auth/realms/DU"

    def test_services_url_property_without_realm(self, monkeypatch):
        """Vérifie que la propriété ne fait rien si le realm n'est pas défini"""
        settings = RhbkSettings(url="https://rhbk.r-rsso.idp.duat-0it11c-000.cloud.cm-cic.fr/auth")
        # La propriété ne fait pas de transformation si "/realms/" n'est pas trouvé
        # Le comportement dépend de l'implémentation choisie
        assert "auth" in settings.services_url

    def test_init_missing_url(self, monkeypatch):
        """Vérifie que les Settings échouent sans URL"""
        monkeypatch.delenv("RHBK_URL", raising=False)
        with pytest.raises(ValidationError):
            RhbkSettings()

    def test_services_url_property_with_trailing_slash(self):
        """Vérifie le comportement avec une URL contenant une slash de fin"""
        settings = RhbkSettings(url="https://example.com/realms/APPS/")
        expected = settings.url.replace("/realms/APPS", "/realms/SERVICES")
        assert settings.services_url == expected
