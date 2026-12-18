"""
Tests unitaires pour dependencies/dev.py

Couvre :
  - _make_dev_user : valeurs par défaut et surcharge via variables d'environnement
  - setup_dev_overrides : enregistrement des overrides FastAPI
  - comportement end-to-end : route protégée accessible sans JWT quand ENVIRONMENT=LOCAL
"""

import pytest
import os
from fastapi import FastAPI
from fastapi.testclient import TestClient

from ei.cmpe.cmpe_api.dependencies.dev import _make_dev_user, setup_dev_overrides
from ei.cmpe.cmpe_api.dependencies.security import admin_authorization, user_authorization
from ei.cmpe.cmpe_api.schemas.user import User
from ei.cmpe.cmpe_api.security.level import SecurityLevel


# =============================================================================
# Tests _make_dev_user
# =============================================================================


class TestMakeDevUser:
    """Tests de la factory _make_dev_user selon les variables d'environnement."""

    def test_default_persoid(self):
        """Sans DEV_PERSOID, le persoid vaut 'persoid'."""
        user = _make_dev_user()
        assert user.persoid == "persoid"

    def test_default_team(self):
        """Sans DEV_TEAM, l'équipe par défaut est '3P30'."""
        user = _make_dev_user()
        assert user.teams == ["3P30"]
        assert user.official_team == "3P30"

    def test_default_level_is_admin(self):
        """3P30 étant une équipe admin, le niveau par défaut est ADMIN."""
        user = _make_dev_user()
        assert user.level == SecurityLevel.ADMIN

    def test_custom_persoid(self, monkeypatch):
        """DEV_PERSOID est utilisé comme identifiant utilisateur."""
        monkeypatch.setenv("DEV_PERSOID", "persoid")
        user = _make_dev_user()
        assert user.persoid == "persoid"

    def test_custom_team_propagated(self, monkeypatch):
        """DEV_TEAM est reflété dans teams et official_team."""
        monkeypatch.setenv("DEV_TEAM", "ABCD")
        user = _make_dev_user()
        assert user.teams == ["ABCD"]
        assert user.official_team == "ABCD"

    def test_team_3p30_gives_admin_level(self, monkeypatch):
        """L'équipe 3P30 produit SecurityLevel.ADMIN."""
        monkeypatch.setenv("DEV_TEAM", "3P30")
        user = _make_dev_user()
        assert user.level == SecurityLevel.ADMIN

    def test_team_3p40_gives_admin_level(self, monkeypatch):
        """L'équipe 3P40 produit SecurityLevel.ADMIN."""
        monkeypatch.setenv("DEV_TEAM", "3P40")
        user = _make_dev_user()
        assert user.level == SecurityLevel.ADMIN

    def test_non_admin_team_gives_user_level(self, monkeypatch):
        """Une équipe quelconque (hors 3P30/3P40) produit SecurityLevel.USER."""
        monkeypatch.setenv("DEV_TEAM", "XYZW")
        user = _make_dev_user()
        assert user.level == SecurityLevel.USER

    def test_returns_user_instance(self):
        """La valeur retournée est bien une instance de User."""
        assert isinstance(_make_dev_user(), User)


# =============================================================================
# Tests setup_dev_overrides
# =============================================================================


class TestSetupDevOverrides:
    """Tests de l'enregistrement des dependency_overrides FastAPI."""

    def test_registers_admin_authorization_override(self):
        """admin_authorization est bien remplacé dans dependency_overrides."""
        app = FastAPI()
        setup_dev_overrides(app)
        assert admin_authorization in app.dependency_overrides

    def test_registers_user_authorization_override(self):
        """user_authorization est bien remplacé dans dependency_overrides."""
        app = FastAPI()
        setup_dev_overrides(app)
        assert user_authorization in app.dependency_overrides

    def test_admin_override_returns_user(self):
        """L'override admin_authorization retourne un User."""
        app = FastAPI()
        setup_dev_overrides(app)
        result = app.dependency_overrides[admin_authorization]()
        assert isinstance(result, User)

    def test_user_override_returns_user(self):
        """L'override user_authorization retourne un User."""
        app = FastAPI()
        setup_dev_overrides(app)
        result = app.dependency_overrides[user_authorization]()
        assert isinstance(result, User)

    def test_both_overrides_return_same_user(self):
        """admin et user authorization retournent le même objet User."""
        app = FastAPI()
        setup_dev_overrides(app)
        admin_result = app.dependency_overrides[admin_authorization]()
        user_result = app.dependency_overrides[user_authorization]()
        assert admin_result == user_result

    def test_override_respects_dev_persoid(self, monkeypatch):
        """DEV_PERSOID est reflété dans l'utilisateur retourné par l'override."""
        monkeypatch.setenv("DEV_PERSOID", "testuser")
        app = FastAPI()
        setup_dev_overrides(app)
        result = app.dependency_overrides[admin_authorization]()
        assert result.persoid == "testuser"

    def test_override_respects_dev_team(self, monkeypatch):
        """DEV_TEAM est reflété dans l'utilisateur retourné par l'override."""
        monkeypatch.setenv("DEV_TEAM", "XYZW")
        app = FastAPI()
        setup_dev_overrides(app)
        result = app.dependency_overrides[user_authorization]()
        assert result.teams == ["XYZW"]
        assert result.level == SecurityLevel.USER


# =============================================================================
# Test end-to-end : route protégée accessible sans JWT
# =============================================================================


def _make_protected_app() -> FastAPI:
    """App FastAPI minimale avec une route admin protégée par admin_authorization."""
    from fastapi import Depends

    app = FastAPI()

    @app.get("/admin/test")
    def admin_route(user: User = Depends(admin_authorization)):
        return {"persoid": user.persoid, "level": user.level.value}

    return app


class TestDevOverridesEndToEnd:
    """
    Vérifie qu'une route protégée par admin_authorization est accessible
    sans en-tête Authorization quand setup_dev_overrides est actif.
    """

    def test_protected_route_returns_dev_user(self):
        """
        Avec les overrides actifs, la route retourne le dev user sans JWT.
        """
        app = _make_protected_app()
        setup_dev_overrides(app)

        client = TestClient(app, raise_server_exceptions=True)
        response = client.get("/admin/test")

        assert response.status_code == 200
        data = response.json()
        assert data["persoid"] == "persoid"
        assert data["level"] == SecurityLevel.ADMIN.value

    def test_protected_route_reflects_custom_persoid(self, monkeypatch):
        """DEV_PERSOID est bien retourné par la route quand les overrides sont actifs."""
        monkeypatch.setenv("DEV_PERSOID", "monuser")
        app = _make_protected_app()
        setup_dev_overrides(app)

        client = TestClient(app, raise_server_exceptions=True)
        response = client.get("/admin/test")

        assert response.status_code == 200
        assert response.json()["persoid"] == "monuser"

    def test_no_overrides_raises_without_jwt(self, mocker):
        """
        Sans override, admin_authorization déclenche une erreur si le JWT est absent.
        Confirme que le bypass est spécifiquement apporté par setup_dev_overrides.
        """
        app = _make_protected_app()
        # Pas d'appel à setup_dev_overrides

        mocker.patch(
            "ei.cmpe.cmpe_api.dependencies.security.SecurityHandler.validate_jwt",
            side_effect=Exception("JWT invalide"),
        )

        client = TestClient(app, raise_server_exceptions=False)
        response = client.get("/admin/test")

        assert response.status_code == 500
