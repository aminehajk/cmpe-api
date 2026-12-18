# =============================================================================
# tests/dependencies/test_security.py
# =============================================================================

"""
Tests unitaires pour :
  - SecurityHandler  : dépendance FastAPI qui orchestre JWT + Astro + niveaux
  - SecurityHandler.validate_jwt : méthode déléguant à EIRHBKValidateJWT

Stratégie de mock (N+2 avec ei.volt.fastapi_utils) :
  - La validation JWT réelle est court-circuitée en patchant
    SecurityHandler.validate_jwt pour qu'il retourne un MagicMock
    simulant un RHBKUser avec .username = persoid.
  - Les appels Astro sont mockés via AstroConnector.get_user.
  - La base de données de test (SQLite en mémoire) est gérée par les fixtures
    globales (conftest.py). allowed_team_in_db crée une équipe autorisée.

Changements par rapport à N+1 :
  - RHBKValidateJWT (sous-classe custom) supprimée → EIRHBKValidateJWT native
  - Le persoid est extrait via rhbk_user.username (plus depuis request.state.jwt_payload)
  - SecurityHandler.validate_jwt() est la nouvelle méthode à mocker
"""

import pytest
from fastapi import HTTPException
from pytest import fixture

from ei.cmpe.cmpe_api.dependencies.security import SecurityHandler
from ei.volt.fastapi_utils.auth.ei_rhbk_validate_jwt import EIRHBKValidateJWT
from ei.cmpe.cmpe_api.lib.astro.connector import astro_user_token_ctx
from ei.cmpe.cmpe_api.lib.astro.user import AstroTeamUser, AstroUser
from ei.cmpe.cmpe_api.security.level import SecurityLevel


# =============================================================================
# Helpers partagés
# =============================================================================


def _make_astro_user(persoid: str, team_codes: list[str]) -> AstroUser:
    """Construit un AstroUser minimal pour les tests."""
    teams = [AstroTeamUser(code=code, manager=False, external=False, official_team=True) for code in team_codes]
    return AstroUser(persoid=persoid, teams=teams)


def _patch_jwt_validator(mocker, persoid: str = "TESTUSER"):
    """
    Patche SecurityHandler.validate_jwt pour retourner un RHBKUser mocké.
    Retourne le mock pour d'éventuelles assertions supplémentaires.
    """
    mock_rhbk_user = mocker.MagicMock()
    mock_rhbk_user.username = persoid

    return mocker.patch(
        "ei.cmpe.cmpe_api.dependencies.security.SecurityHandler.validate_jwt",
        return_value=mock_rhbk_user,
    )


# =============================================================================
# TestSecurityHandlerValidateJwt
# =============================================================================


class TestSecurityHandlerValidateJwt:
    """
    Tests de la méthode SecurityHandler.validate_jwt.

    Cette méthode crée une instance EIRHBKValidateJWT à chaque appel,
    l'invoque sur la request, puis extrait et retourne le RHBKUser.
    """

    def test_validate_jwt_creates_ei_rhbk_validator_with_correct_params(self, mocker):
        """EIRHBKValidateJWT est instancié avec issuer_url, ca_bundle_path et logger."""
        mock_validator_instance = mocker.MagicMock()
        mock_rhbk_user = mocker.MagicMock()
        mock_validator_instance.extract_user_from_request.return_value = mock_rhbk_user
        mock_EIRHBKValidateJWT = mocker.patch(
            "ei.cmpe.cmpe_api.dependencies.security.EIRHBKValidateJWT",
            return_value=mock_validator_instance,
        )

        handler = SecurityHandler(SecurityLevel.USER)
        mock_request = mocker.MagicMock()

        result = handler.validate_jwt(mock_request)

        mock_EIRHBKValidateJWT.assert_called_once_with(
            issuer_url=handler.issuer_url,
            ca_bundle_path=handler.ca_bundle_path,
            logger=handler._rhbk_logger,
        )

    def test_validate_jwt_calls_validator_then_extracts_user(self, mocker):
        """Le validateur est appelé avec la request, puis extract_user_from_request est invoqué."""
        mock_validator_instance = mocker.MagicMock()
        mock_rhbk_user = mocker.MagicMock()
        mock_validator_instance.extract_user_from_request.return_value = mock_rhbk_user
        mocker.patch(
            "ei.cmpe.cmpe_api.dependencies.security.EIRHBKValidateJWT",
            return_value=mock_validator_instance,
        )

        handler = SecurityHandler(SecurityLevel.USER)
        mock_request = mocker.MagicMock()

        result = handler.validate_jwt(mock_request)

        mock_validator_instance.assert_called_once_with(mock_request)
        mock_validator_instance.extract_user_from_request.assert_called_once_with(mock_request)
        assert result == mock_rhbk_user


# =============================================================================
# TestSecurityHandler
# =============================================================================


class TestSecurityHandler:
    """
    Tests du SecurityHandler : orchestration JWT + Astro + niveaux d'accès.

    Niveaux testés :
      ADMIN   → équipe 3P30 ou 3P40
      USER    → équipe présente dans la table allowed_teams (mais pas admin)
      ANONYMOUS → aucune équipe autorisée  → 403 si handler >= USER
    """

    # ─── Fixtures locales ────────────────────────────────────────────────────

    @fixture
    def security_handler(self):
        """SecurityHandler configuré pour le niveau ADMIN."""
        yield SecurityHandler(SecurityLevel.ADMIN)

    @fixture
    def security_handler_user(self):
        """SecurityHandler configuré pour le niveau USER."""
        yield SecurityHandler(SecurityLevel.USER)

    # ─── Tests d'initialisation ──────────────────────────────────────────────

    def test_init_stores_authorization_level(self):
        handler = SecurityHandler(SecurityLevel.ADMIN)
        assert handler.authorization_level == SecurityLevel.ADMIN

    def test_init_stores_user_authorization_level(self):
        handler = SecurityHandler(SecurityLevel.USER)
        assert handler.authorization_level == SecurityLevel.USER

    def test_init_stores_issuer_url(self):
        """L'URL RHBK est récupérée depuis les settings et stockée."""
        handler = SecurityHandler(SecurityLevel.ADMIN)
        assert handler.issuer_url is not None
        assert isinstance(handler.issuer_url, str)

    # ─── Tests __call__ : niveau ADMIN ───────────────────────────────────────

    def test_call_assigns_admin_level_for_3p30_team(
        self,
        mock_request,
        mock_validate_jwt,
        team_code_admin,
        mock_astro_connector_get_user,
        astro_handler,
        allowed_team_handler,
        security_handler,
    ):
        """
        Un utilisateur membre de l'équipe 3P30 reçoit le niveau ADMIN,
        indépendamment de la liste allowed_teams en base.
        """
        expected = mock_astro_connector_get_user.return_value
        mock_validate_jwt.return_value.username = expected.persoid

        user = security_handler.__call__(
            request=mock_request,
            astro_handler=astro_handler,
            allowed_team_handler=allowed_team_handler,
        )

        assert user.persoid == expected.persoid
        assert team_code_admin in user.teams
        assert user.level == SecurityLevel.ADMIN

    def test_call_assigns_admin_level_for_3p40_team(
        self,
        mock_request,
        mocker,
        astro_handler,
        allowed_team_handler,
        security_handler,
        make_persoid,
    ):
        """L'équipe 3P40 confère également le niveau ADMIN."""
        persoid = make_persoid()
        _patch_jwt_validator(mocker, persoid)
        mocker.patch(
            "ei.cmpe.cmpe_api.lib.astro.connector.AstroConnector.get_user",
            return_value=_make_astro_user(persoid, ["3P40"]),
        )

        user = security_handler.__call__(
            request=mock_request,
            astro_handler=astro_handler,
            allowed_team_handler=allowed_team_handler,
        )

        assert user.level == SecurityLevel.ADMIN

    # ─── Tests __call__ : niveau USER ────────────────────────────────────────

    def test_call_assigns_user_level_for_allowed_team(
        self,
        mock_request,
        mocker,
        allowed_team_in_db,
        astro_handler,
        allowed_team_handler,
        security_handler_user,
        make_persoid,
    ):
        """
        Un utilisateur membre d'une équipe autorisée (non-admin) reçoit USER.
        Le handler est configuré pour accepter USER.
        """
        persoid = make_persoid()
        _patch_jwt_validator(mocker, persoid)
        mocker.patch(
            "ei.cmpe.cmpe_api.lib.astro.connector.AstroConnector.get_user",
            return_value=_make_astro_user(persoid, [allowed_team_in_db.code]),
        )

        user = security_handler_user.__call__(
            request=mock_request,
            astro_handler=astro_handler,
            allowed_team_handler=allowed_team_handler,
        )

        assert user.level == SecurityLevel.USER
        assert user.persoid == persoid
        assert allowed_team_in_db.code in user.teams

    def test_call_user_returns_correct_official_team(
        self,
        mock_request,
        mocker,
        allowed_team_in_db,
        astro_handler,
        allowed_team_handler,
        security_handler_user,
        make_persoid,
    ):
        """L'équipe officielle retournée est bien celle marquée official_team=True."""
        persoid = make_persoid()
        _patch_jwt_validator(mocker, persoid)
        mocker.patch(
            "ei.cmpe.cmpe_api.lib.astro.connector.AstroConnector.get_user",
            return_value=_make_astro_user(persoid, [allowed_team_in_db.code]),
        )

        user = security_handler_user.__call__(
            request=mock_request,
            astro_handler=astro_handler,
            allowed_team_handler=allowed_team_handler,
        )

        assert user.official_team == allowed_team_in_db.code

    # ─── Tests __call__ : 403 Forbidden ──────────────────────────────────────

    def test_call_raises_403_anonymous_on_user_handler(
        self,
        mock_request,
        mocker,
        astro_handler,
        allowed_team_handler,
        security_handler_user,
        make_persoid,
        make_team_code,
    ):
        """
        Un utilisateur sans équipe autorisée (ANONYMOUS) déclenche 403
        si le handler requiert au minimum USER.
        """
        persoid = make_persoid()
        _patch_jwt_validator(mocker, persoid)
        mocker.patch(
            "ei.cmpe.cmpe_api.lib.astro.connector.AstroConnector.get_user",
            return_value=_make_astro_user(persoid, [make_team_code()]),
        )

        with pytest.raises(HTTPException) as exc_info:
            security_handler_user.__call__(
                request=mock_request,
                astro_handler=astro_handler,
                allowed_team_handler=allowed_team_handler,
            )

        assert exc_info.value.status_code == 403

    def test_call_raises_403_user_level_on_admin_handler(
        self,
        mock_request,
        mocker,
        allowed_team_in_db,
        astro_handler,
        allowed_team_handler,
        security_handler,
        make_persoid,
    ):
        """
        Un utilisateur USER (équipe autorisée, non 3P30/3P40) déclenche 403
        si le handler requiert ADMIN.
        """
        persoid = make_persoid()
        _patch_jwt_validator(mocker, persoid)
        mocker.patch(
            "ei.cmpe.cmpe_api.lib.astro.connector.AstroConnector.get_user",
            return_value=_make_astro_user(persoid, [allowed_team_in_db.code]),
        )

        with pytest.raises(HTTPException) as exc_info:
            security_handler.__call__(
                request=mock_request,
                astro_handler=astro_handler,
                allowed_team_handler=allowed_team_handler,
            )

        assert exc_info.value.status_code == 403

    # ─── Tests __call__ : 401 Unauthorized ───────────────────────────────────

    def test_call_raises_401_when_persoid_is_none(
        self,
        mock_request,
        mocker,
        astro_handler,
        allowed_team_handler,
        security_handler,
    ):
        """
        Lève 401 si rhbk_user.username est None.
        Cas typique : token RHBK valide structurellement mais sans identité utilisateur.
        """
        mock_rhbk_user = mocker.MagicMock()
        mock_rhbk_user.username = None
        mocker.patch("ei.cmpe.cmpe_api.dependencies.security.SecurityHandler.validate_jwt", return_value=mock_rhbk_user)

        with pytest.raises(HTTPException) as exc_info:
            security_handler.__call__(
                request=mock_request,
                astro_handler=astro_handler,
                allowed_team_handler=allowed_team_handler,
            )

        assert exc_info.value.status_code == 401

    def test_call_raises_401_when_persoid_is_empty_string(
        self,
        mock_request,
        mocker,
        astro_handler,
        allowed_team_handler,
        security_handler,
    ):
        """Lève 401 si rhbk_user.username est une chaîne vide (falsy)."""
        mock_rhbk_user = mocker.MagicMock()
        mock_rhbk_user.username = ""
        mocker.patch("ei.cmpe.cmpe_api.dependencies.security.SecurityHandler.validate_jwt", return_value=mock_rhbk_user)

        with pytest.raises(HTTPException) as exc_info:
            security_handler.__call__(
                request=mock_request,
                astro_handler=astro_handler,
                allowed_team_handler=allowed_team_handler,
            )

        assert exc_info.value.status_code == 401

    # ─── Tests __call__ : extraction du persoid via RHBKUser ─────────────────

    def test_call_uses_username_from_rhbk_user_as_persoid(
        self,
        mock_request,
        mocker,
        allowed_team_in_db,
        astro_handler,
        allowed_team_handler,
        security_handler_user,
        make_persoid,
    ):
        """
        Le persoid est extrait depuis rhbk_user.username (fourni par EIRHBKValidateJWT).
        C'est EIRHBKValidateJWT qui gère en interne la lecture du champ 'ei:persoid'.
        """
        persoid = make_persoid()
        _patch_jwt_validator(mocker, persoid)
        mocker.patch(
            "ei.cmpe.cmpe_api.lib.astro.connector.AstroConnector.get_user",
            return_value=_make_astro_user(persoid, [allowed_team_in_db.code]),
        )

        user = security_handler_user.__call__(
            request=mock_request,
            astro_handler=astro_handler,
            allowed_team_handler=allowed_team_handler,
        )

        assert user.persoid == persoid

    # ─── Tests __call__ : extraction du token Bearer ─────────────────────────

    def test_call_extracts_raw_token_from_bearer_header(
        self,
        mocker,
        allowed_team_in_db,
        astro_handler,
        allowed_team_handler,
        security_handler_user,
        make_persoid,
    ):
        """
        Le token brut (sans 'Bearer ') est extrait et injecté dans le context var
        pour que l'AstroConnector puisse l'ajouter dans EuroInfo-UserIdentity.
        """
        raw_token = "my.jwt.token"
        request = mocker.MagicMock()
        request.headers = {"Authorization": f"Bearer {raw_token}"}

        persoid = make_persoid()
        _patch_jwt_validator(mocker, persoid)
        mocker.patch(
            "ei.cmpe.cmpe_api.lib.astro.connector.AstroConnector.get_user",
            return_value=_make_astro_user(persoid, [allowed_team_in_db.code]),
        )

        # Capture la valeur du context var pendant l'appel
        captured_token = []

        def _capture_and_call(p):
            captured_token.append(astro_user_token_ctx.get())
            return _make_astro_user(persoid, [allowed_team_in_db.code])

        mocker.patch.object(astro_handler, "get_user", side_effect=_capture_and_call)

        security_handler_user.__call__(
            request=request,
            astro_handler=astro_handler,
            allowed_team_handler=allowed_team_handler,
        )

        assert captured_token[0] == raw_token

    def test_call_handles_token_without_bearer_prefix(
        self,
        mocker,
        allowed_team_in_db,
        astro_handler,
        allowed_team_handler,
        security_handler_user,
        make_persoid,
    ):
        """
        En N+2, si le header Authorization ne contient pas d'espace ('Type Token'),
        user_token vaut None (le header brut n'est pas utilisé tel quel).
        Le handler ne doit pas planter — la JWT validation est mockée.
        """
        request = mocker.MagicMock()
        request.headers = {"Authorization": "raw-token-without-prefix"}

        persoid = make_persoid()
        _patch_jwt_validator(mocker, persoid)
        mocker.patch(
            "ei.cmpe.cmpe_api.lib.astro.connector.AstroConnector.get_user",
            return_value=_make_astro_user(persoid, [allowed_team_in_db.code]),
        )

        # Capture la valeur du context var pour vérifier que user_token est None
        captured_token = []

        def _capture_and_call(p):
            captured_token.append(astro_user_token_ctx.get())
            return _make_astro_user(persoid, [allowed_team_in_db.code])

        mocker.patch.object(astro_handler, "get_user", side_effect=_capture_and_call)

        user = security_handler_user.__call__(
            request=request,
            astro_handler=astro_handler,
            allowed_team_handler=allowed_team_handler,
        )

        assert user is not None
        # En N+2 : split(" ", 1) → une seule partie → user_token = None
        assert captured_token[0] is None

    def test_call_handles_missing_authorization_header(
        self,
        mocker,
        allowed_team_in_db,
        astro_handler,
        allowed_team_handler,
        security_handler_user,
        make_persoid,
    ):
        """
        En l'absence de header Authorization, user_token vaut None.
        La JWT validation étant mockée, le flux continue normalement.
        """
        request = mocker.MagicMock()
        request.headers = {}

        persoid = make_persoid()
        _patch_jwt_validator(mocker, persoid)
        mocker.patch(
            "ei.cmpe.cmpe_api.lib.astro.connector.AstroConnector.get_user",
            return_value=_make_astro_user(persoid, [allowed_team_in_db.code]),
        )

        user = security_handler_user.__call__(
            request=request,
            astro_handler=astro_handler,
            allowed_team_handler=allowed_team_handler,
        )
        assert user is not None

    # ─── Tests __call__ : nettoyage du context var ───────────────────────────

    def test_call_clears_context_var_after_successful_call(
        self,
        mock_request,
        mocker,
        allowed_team_in_db,
        astro_handler,
        allowed_team_handler,
        security_handler_user,
        make_persoid,
    ):
        """
        astro_user_token_ctx doit être remis à None dans le bloc finally,
        même en cas de succès, pour éviter les fuites entre requêtes.
        """
        persoid = make_persoid()
        _patch_jwt_validator(mocker, persoid)
        mocker.patch(
            "ei.cmpe.cmpe_api.lib.astro.connector.AstroConnector.get_user",
            return_value=_make_astro_user(persoid, [allowed_team_in_db.code]),
        )

        astro_user_token_ctx.set("previous-token")

        security_handler_user.__call__(
            request=mock_request,
            astro_handler=astro_handler,
            allowed_team_handler=allowed_team_handler,
        )

        assert astro_user_token_ctx.get() is None

    def test_call_clears_context_var_after_exception_in_try_block(
        self,
        mock_request,
        mocker,
        astro_handler,
        allowed_team_handler,
        security_handler,
    ):
        """
        astro_user_token_ctx doit être nettoyé même quand une exception est levée
        à l'intérieur du bloc try (ex. : username=None → 401).

        Note N+2 : validate_jwt() est appelé AVANT astro_user_token_ctx.set().
        Si validate_jwt lève une exception, le context var n'est jamais modifié
        et le bloc finally ne s'exécute pas. Seules les exceptions dans le try
        garantissent le nettoyage via finally.
        """
        mock_rhbk_user = mocker.MagicMock()
        mock_rhbk_user.username = None  # Déclenche un 401 à l'intérieur du try
        mocker.patch("ei.cmpe.cmpe_api.dependencies.security.SecurityHandler.validate_jwt", return_value=mock_rhbk_user)

        astro_user_token_ctx.set("previous-token")

        with pytest.raises(HTTPException):
            security_handler.__call__(
                request=mock_request,
                astro_handler=astro_handler,
                allowed_team_handler=allowed_team_handler,
            )

        assert astro_user_token_ctx.get() is None

    # ─── Tests __call__ : effective_teams ────────────────────────────────────

    def test_call_effective_teams_contains_allowed_team(
        self,
        mock_request,
        mocker,
        allowed_team_in_db,
        astro_handler,
        allowed_team_handler,
        security_handler_user,
        make_persoid,
    ):
        """effective_teams contient les équipes du user présentes dans allowed_teams."""
        persoid = make_persoid()
        _patch_jwt_validator(mocker, persoid)
        mocker.patch(
            "ei.cmpe.cmpe_api.lib.astro.connector.AstroConnector.get_user",
            return_value=_make_astro_user(persoid, [allowed_team_in_db.code]),
        )

        user = security_handler_user.__call__(
            request=mock_request,
            astro_handler=astro_handler,
            allowed_team_handler=allowed_team_handler,
        )

        assert allowed_team_in_db.code in user.effective_teams

    def test_call_effective_teams_excludes_non_allowed_team(
        self,
        mock_request,
        mocker,
        allowed_team_in_db,
        astro_handler,
        allowed_team_handler,
        security_handler_user,
        make_persoid,
        make_team_code,
    ):
        """effective_teams exclut les équipes Astro qui ne sont pas dans allowed_teams."""
        persoid = make_persoid()
        non_allowed = make_team_code()
        _patch_jwt_validator(mocker, persoid)
        mocker.patch(
            "ei.cmpe.cmpe_api.lib.astro.connector.AstroConnector.get_user",
            return_value=_make_astro_user(persoid, [allowed_team_in_db.code, non_allowed]),
        )

        user = security_handler_user.__call__(
            request=mock_request,
            astro_handler=astro_handler,
            allowed_team_handler=allowed_team_handler,
        )

        assert allowed_team_in_db.code in user.effective_teams
        assert non_allowed not in user.effective_teams

    def test_call_effective_teams_is_subset_of_teams(
        self,
        mock_request,
        mocker,
        allowed_team_in_db,
        astro_handler,
        allowed_team_handler,
        security_handler_user,
        make_persoid,
        make_team_code,
    ):
        """effective_teams est toujours un sous-ensemble de teams."""
        persoid = make_persoid()
        extra_teams = [make_team_code(), make_team_code()]
        all_teams = [allowed_team_in_db.code] + extra_teams
        _patch_jwt_validator(mocker, persoid)
        mocker.patch(
            "ei.cmpe.cmpe_api.lib.astro.connector.AstroConnector.get_user",
            return_value=_make_astro_user(persoid, all_teams),
        )

        user = security_handler_user.__call__(
            request=mock_request,
            astro_handler=astro_handler,
            allowed_team_handler=allowed_team_handler,
        )

        assert set(user.effective_teams).issubset(set(user.teams))

    def test_call_effective_teams_empty_when_no_allowed_team_matches(
        self,
        mock_request,
        mocker,
        astro_handler,
        allowed_team_handler,
        make_persoid,
        make_team_code,
    ):
        """
        effective_teams est vide si aucune équipe du user n'est dans allowed_teams.
        Le niveau ADMIN (3P30/3P40) est accordé hors du mécanisme allowed_teams,
        donc un admin peut avoir effective_teams vide.
        """
        persoid = make_persoid()
        _patch_jwt_validator(mocker, persoid)
        mocker.patch(
            "ei.cmpe.cmpe_api.lib.astro.connector.AstroConnector.get_user",
            return_value=_make_astro_user(persoid, ["3P30"]),
        )
        admin_handler = SecurityHandler(SecurityLevel.ADMIN)

        user = admin_handler.__call__(
            request=mock_request,
            astro_handler=astro_handler,
            allowed_team_handler=allowed_team_handler,
        )

        assert user.level == SecurityLevel.ADMIN
        assert user.effective_teams == []
