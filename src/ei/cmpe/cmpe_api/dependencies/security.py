import logging
from typing import Annotated

from ei.volt.fastapi_utils.auth.ei_rhbk_validate_jwt import EIRHBKValidateJWT, RHBKUser
from fastapi import Depends, HTTPException, Request, status
from loguru import logger

from ei.cmpe.cmpe_api.config import get_rhbk_settings
from ei.cmpe.cmpe_api.dependencies.handlers import get_allowed_team_handler, get_astro_handler
from ei.cmpe.cmpe_api.handlers import AllowedTeamHandler, AstroHandler
from ei.cmpe.cmpe_api.lib.astro.connector import astro_user_token_ctx
from ei.cmpe.cmpe_api.schemas.user import User
from ei.cmpe.cmpe_api.security.level import SecurityLevel
from ei.cmpe.cmpe_api.static import CA_BUNDLE_PATH


class SecurityHandler:
    """
    Handler pour la sécurité de l'application :
    - Valide le JWT RHBK (appel manuel)
    - Récupère l'identité de l'utilisateur via Astro
    - Vérifie les permissions d'équipe
    """

    def __init__(self, authorization_level: SecurityLevel):
        self.authorization_level = authorization_level
        self.issuer_url = get_rhbk_settings().url
        self.ca_bundle_path = CA_BUNDLE_PATH
        self._rhbk_logger = logging.getLogger(f"security.{authorization_level.value}")

    def __call__(
        self,
        request: Request,
        astro_handler: Annotated[AstroHandler, Depends(get_astro_handler)],
        allowed_team_handler: Annotated[AllowedTeamHandler, Depends(get_allowed_team_handler)],
    ) -> User:
        """
        Valide l'accès utilisateur et retourne l'objet User enrichi (Teams, Level).
        """
        # 1. Validation manuelle du JWT RHBK
        rhbk_user = self.validate_jwt(request)

        # 2. Injection du token utilisateur dans le contexte (pour ASTRO)
        auth_header = request.headers.get("Authorization")
        user_token = None

        if auth_header:
            parts = auth_header.split(" ", 1)
            if len(parts) > 1:
                user_token = parts[1]

        astro_user_token_ctx.set(user_token)

        try:
            # 3. Extraction du persoid depuis RHBKUser
            persoid = rhbk_user.username

            if not persoid:
                logger.warning("Persoid not found in RHBKUser payload.")
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="No persoid found in JWT token.",
                )

            logger.info(f"Extracted persoid from RHBK JWT: {persoid}")

            # 4. Appel au connector Astro avec le persoid
            user_astro = astro_handler.get_user(persoid)

            user_persoid = user_astro.persoid
            user_team = user_astro.get_team_names()
            user_official_team = user_astro.get_official_team()

            # 5. Vérification autorisations équipes
            allowed_teams = allowed_team_handler.fetch_in_db()
            allowed_team_codes = [team.code for team in allowed_teams]

            is_authorized = any(code in user_team for code in allowed_team_codes)

            # 6. Calcul du niveau de sécurité
            if "3P30" in user_team or "3P40" in user_team:
                user_level = SecurityLevel.ADMIN
            elif is_authorized:
                user_level = SecurityLevel.USER
            else:
                user_level = SecurityLevel.ANONYMOUS

            # 7. Contrôle d'accès
            if user_level < self.authorization_level:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="The current user does not have access to this endpoint.",
                )

            # 8. Retour de l'objet User (Enum directement, pas .value)
            effective_teams = [t for t in user_team if t in allowed_team_codes]
            return User(
                persoid=user_persoid,
                teams=user_team,
                level=user_level,  # ✅ SecurityLevel enum
                effective_teams=effective_teams,
                official_team=user_official_team,
            )

        finally:
            # 9. Nettoyage du contexte après la requête
            astro_user_token_ctx.set(None)

    def validate_jwt(self, request: Request) -> RHBKUser:
        """
        Valide le JWT RHBK et retourne l'utilisateur.
        """
        jwt_validator = EIRHBKValidateJWT(
            issuer_url=self.issuer_url, ca_bundle_path=self.ca_bundle_path, logger=self._rhbk_logger
        )

        jwt_validator(request)
        return jwt_validator.extract_user_from_request(request)


admin_authorization = SecurityHandler(SecurityLevel.ADMIN)
user_authorization = SecurityHandler(SecurityLevel.USER)
