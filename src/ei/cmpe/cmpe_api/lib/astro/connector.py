"""
Definition of the class Astro, used to interact with
the so-called Astro application

Documentation : https://wlib-SI.cm-cic.fr/?mnc=SRVIPX&typ=VIEWDOC&par=CodeObjet:0990057573;CodeSitePixis:99;Fede:11;Banque:10278;Guichet:00111
"""

import contextvars
import re
from typing import Any

import requests
from loguru import logger

from ei.cmpe.cmpe_api.config import get_astro_settings, get_rhbk_settings
from ei.cmpe.cmpe_api.exceptions import AstroUserBadFormatError, AstroUserNotFoundException
from ei.cmpe.cmpe_api.lib.astro.user import AstroTeamUser, AstroUser
from ei.cmpe.cmpe_api.lib.auth.aapi_token_client import AapiTokenClient
from ei.cmpe.cmpe_api.lib.connector import Connector

regex_persoid = re.compile(r"^[A-Z]{1,8}$")
# As AstroConnector is a singleton, we use a "context var" in order manage user in thread. Doing so we avoid to inject Request object in all calls.
astro_user_token_ctx: contextvars.ContextVar[str | None] = contextvars.ContextVar("astro_user_token_ctx", default=None)


class AstroConnector(Connector):
    def __init__(self):
        super().__init__(get_astro_settings().url)

        # Récupération de l'URL RHSSO SERVICES via la propriété du settings
        sso_services_base_url = get_rhbk_settings().services_url
        # Construction de l'endpoint complet pour le token
        self._aapi_token_url = f"{sso_services_base_url}/protocol/openid-connect/token"

        self._token_client = AapiTokenClient(sso_token_url=self._aapi_token_url, scope=get_astro_settings().aapi_scope)

    def set_user_token(self, token: str | None) -> None:
        """
        Set the user token in the context for the current request.
        Call this before making any ASTRO calls if you want to forward the user identity.
        """
        astro_user_token_ctx.set(token)

    def clear_user_token(self) -> None:
        """
        Clear the user token from the context.
        """
        astro_user_token_ctx.set(None)

    @property
    def headers(self) -> dict:
        """
        Override headers property to include the Authorization Bearer token for AAPI
        AND the User Token if available in the request context.
        """
        # 1. Get Service Token (Existing logic)
        base_headers = super().headers
        token = self._token_client.get_token()

        result_headers = dict(base_headers)

        if token:
            # Standard header for "Service-to-Service" auth
            result_headers["Authorization"] = f"Bearer {token}"

        # 2. Get User Token from Context (New logic)
        user_token = astro_user_token_ctx.get()
        if user_token:
            # We add specific header for User token
            # See PIXIS doc 0990065313:https://wlib-SI.cm-cic.fr/?mnc=SRVIPX&typ=VIEWDOC&par=CodeObjet:0990065313;CodeSitePixis:99;Fede:11;Banque:10278;Guichet:00111
            result_headers["EuroInfo-UserIdentity"] = user_token
            logger.debug("User token added to Astro request headers")

        return result_headers

    def get(  # type: ignore[override]
        self, url: str | None = None, params: Any | None = None, headers: dict | None = None
    ) -> list | dict:
        logger.debug(f"Sending GET request to {self.root_url}{url} with params: {params} and headers: {headers}")

        resp = super().get(url=url, params=params, headers=headers)
        logger.debug(f"Received response from ASTRO: {resp.status_code} - {resp.text}")

        # Log existing response if available
        try:
            response_json = resp.json()  # type: ignore[union-attr]
            logger.debug(f"Response JSON: {response_json}")  # type: ignore[union-attr]
        except ValueError:
            logger.debug("Response is not JSON")

        return resp.json()  # type: ignore[union-attr]

    @classmethod
    def check_persoid(cls, persoid: str) -> None:
        """
        Check if the persoid passed in parameters is really a persoid, respecting the regex r"^[A-Z]{1,8}$"
        :param persoid: string to test
        :raises AstroUserBadFormatError: if the persoid is not valid
        """
        if not regex_persoid.fullmatch(persoid):
            raise AstroUserBadFormatError(persoid=persoid)

    @classmethod
    def parse_payload(
        cls, payload: list[dict[Any, Any]], managed_teams: list[dict[Any, Any]] | None = None
    ) -> AstroUser:
        """
        Parse the payload, provided by Astro, and construct dictionary describing the user.
        :param payload: the payload provided by Astro (structuresOfUser response)
        :param managed_teams: additional sub-teams from subChildStructures calls (RESP structures)
        :return: a User
        """
        persoid: str = payload[0].get("persoId")  # type: ignore[assignment]

        user_teams: dict[str, AstroTeamUser] = {}

        # TODO MAYBE If the user does not have a team attached "origin code" use "label"
        for d in payload:
            assert persoid == d.get("persoId")  # noqa: S101  # Check if each PersoId provided is identical

            team_origin_code = d["structure"].get("originCode")
            user_team_role = d.get("roleCode")

            team = AstroTeamUser(
                code=team_origin_code,
                manager=user_team_role == "RESP",
                external=user_team_role == "MBREXT",
                official_team=user_team_role in ("MBREXT", "MBRINT"),
            )

            if user_teams.get(team_origin_code):
                if team.manager:  # Overwrite team if the user is the manager
                    user_teams[team_origin_code] = team
            else:
                user_teams[team_origin_code] = team

        # Add sub-teams from managed structures (RESP), skipping already known teams
        for sub in managed_teams or []:
            code = sub.get("originCode")
            if code and code not in user_teams:
                user_teams[code] = AstroTeamUser(
                    code=code,
                    manager=False,
                    external=False,
                    official_team=False,
                )

        return AstroUser(persoid=persoid, teams=user_teams.values())  # type: ignore[arg-type]

    def get_sub_child_structures(self, structure_identifier: str) -> list[dict[Any, Any]]:
        """
        Get the active sub-teams of a structure the user is responsible for.

        :param structure_identifier: Astro identifier of the RESP structure
        :return: list of active sub-team records, empty if the structure is a leaf node (404)
        """
        url = f"/structures/{structure_identifier}/subChildStructures"
        try:
            data: list = self.get(url=url)  # type: ignore[assignment]
        except requests.exceptions.HTTPError as e:
            if e.response is not None and e.response.status_code == 404:
                logger.debug(f"Structure {structure_identifier} has no sub-teams (leaf mode)")
                return []
            raise
        return [item for item in data if item.get("state") == "active"]

    def get_user(self, persoid: str) -> AstroUser:
        """
        Get user information from persoid.

        :param persoid: Team code searched (eg: COURMOXA or courmoxa@CDM.CM-CIC.FR).
        :raises AstroUserNotFoundException: if the persoid is not found in Astro
        :raises AstroUserBadFormatError: if the persoid is bad formatted
        :return: an User
        """
        url = "/structures/structuresOfUser"

        persoid = persoid.split("@", maxsplit=1)[0].upper()
        self.check_persoid(persoid)

        params = {"persoId": persoid}
        logger.debug(f"Fetching user with persoid: {persoid}")

        data: list = self.get(url=url, params=params)  # type: ignore[assignment]

        if not data:
            logger.error(f"User with persoid {persoid} not found in ASTRO")
            raise AstroUserNotFoundException(persoid)

        # For each structure where user is RESP, fetch active sub-teams
        managed_teams: list[dict[Any, Any]] = []
        resp_identifiers = [d["structure"]["identifier"] for d in data if d.get("roleCode") == "RESP"]
        for identifier in resp_identifiers:
            sub_teams = self.get_sub_child_structures(identifier)
            managed_teams.extend(sub_teams)
            logger.debug(f"Fetched {len(sub_teams)} sub-teams for RESP structure {identifier}")

        return self.parse_payload(data, managed_teams=managed_teams)

    def handle_response(self, resp):
        try:
            resp.raise_for_status()  # Raise an exception for HTTP error codes
        except requests.exceptions.HTTPError as http_err:
            logger.error(f"HTTP error occurred: {http_err}")
            logger.error(f"Response text: {resp.text}")
            raise

    def get_structure_from_origin_code(self, origin_code: str, typology: str) -> dict:
        """
        Get structure informations
        This "only" used for pinging Astro, not used for the application.

        :param origin_code: origin code
        :param typology: typology
        :return: a dictionary of informations
        """
        url = f"/structures-from-origin-code/{origin_code}/{typology}"
        return self.get(url)  # type: ignore[return-value]
