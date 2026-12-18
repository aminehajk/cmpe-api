"""
Module AAPI Token Client
Provides a client for retrieving Service Account (AAPI) tokens from RHBK.
This client caches the token to avoid excessive calls to the Identity Provider.
"""

from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

import requests
from loguru import logger


class AapiTokenClient:
    """
    Client for interacting with RHBK to retrieve AAPI tokens.
    Implements a simple cache to respect the 300s expiration defined in RHBK.
    """

    # Module-level cache
    _token_cache: dict[str, Any] = {
        "token": None,
        "expires_at": None,
    }

    def __init__(
        self,
        sso_token_url: str,
        scope: str,
        token_path: str = "/var/run/secrets/kubernetes.io/serviceaccount/token",  # noqa: S107
    ):
        """
        Initialize AAPI Token Client.
        :param sso_token_url: Full URL to the token endpoint: .../realms/SERVICES/protocol/openid-connect/token
        :param scope: The Universal Service Name (USN)
        :param token_path: Path to the Kubernetes service account token
        """
        self.sso_token_url = sso_token_url
        self.scope = scope
        self.token_path = token_path

        logger.debug(f"AAPI Token Client initialized with token endpoint: {self.sso_token_url}")

    def _fetch_from_file(self) -> str:
        """
        Read the Kubernetes service account token from the mounted volume.
        :return: The raw token string
        :raises FileNotFoundError: If the token file does not exist
        """
        path = Path(self.token_path)
        if not path.exists():
            raise FileNotFoundError(f"Kubernetes service account token not found at {self.token_path}")
        return path.read_text(encoding="utf-8").strip()

    def _request_token(self, kube_token: str) -> str | None:
        """
        Request an AAPI token from RHBK using the Kube token as client_assertion.
        :param kube_token: The raw Kubernetes service account token
        :return: The access_token if successful, None otherwise
        """
        # Construct headers as per documentation
        headers = {"Content-Type": "application/x-www-form-urlencoded"}

        # Prepare payload
        data = {
            "client_id": "scompap2-generic-client",
            "client_assertion_type": "urn:ietf:params:oauth:client-assertion-type:jwt-bearer",
            "client_assertion": kube_token,
            "grant_type": "password",
            "aapi_scope": self.scope,
        }

        try:
            logger.debug(f"Sending request to {self.sso_token_url}")  # CORRECTED: sso_token_url instead of sso_aapi_url
            resp = requests.post(self.sso_token_url, data=data, headers=headers)
            resp.raise_for_status()

            token_data = resp.json()
            access_token = token_data.get("access_token")
            if not access_token:
                logger.warning("Token response did not contain 'access_token'")
                return None

            return access_token
        except requests.exceptions.HTTPError as e:
            logger.error(f"RHBK Token request failed (HTTP {e.response.status_code}): {e}")
            return None
        except Exception as e:
            logger.exception(f"Unexpected error fetching AAPI token: {e}")
            return None

    def get_token(self) -> str | None:
        """
        Get a valid AAPI token from cache or refresh if expired.
        :return: The AAPI access token string
        """
        now = datetime.now()

        # Check cache validity
        if self._token_cache["expires_at"] and now < self._token_cache["expires_at"] and self._token_cache["token"]:
            return self._token_cache["token"]

        try:
            kube_token = self._fetch_from_file()
            token = self._request_token(kube_token)

            if token:
                # Cache for slightly less than 300s (expires_in from RHBK)
                # We use 290s to be safe
                self._token_cache["token"] = token
                self._token_cache["expires_at"] = now + timedelta(seconds=290)
                logger.debug("AAPI token successfully fetched and cached.")
            else:
                logger.error("Failed to fetch AAPI token from RHBK.")
                # Even if failed, cache briefly to prevent hammering RHBK on repeated errors
                self._token_cache["expires_at"] = now + timedelta(seconds=60)

        except Exception as e:
            logger.exception(f"Error in AAPI token fetching flow: {e}")
            # Even if failed, cache briefly to prevent hammering RHBK on repeated errors
            self._token_cache["expires_at"] = now + timedelta(seconds=60)

        return self._token_cache["token"]
