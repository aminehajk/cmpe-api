"""
Definition of Vault, a class to interaction with Vault

Documentation : https://pages-si.cloud.cm-cic.fr/cmaf/ei/3000/3p00/3p20/cake/welcome-kit/fr/tools/vault/pyvault/
"""

from pathlib import Path

import requests
from loguru import logger
from r_caid.pyvault import errors, vault

from ei.cmpe.cmpe_api.config import get_vault_settings
from ei.cmpe.cmpe_api.exceptions import VaultUnauthorizedException


class Vault(vault.Vault):
    def __init__(self):
        vault_settings = get_vault_settings()

        self.url = vault_settings.url
        self.cluster = vault_settings.auth_method
        self.token_path = "/var/run/secrets/kubernetes.io/serviceaccount/token"  # noqa: S105

        # Log the availability of the file, without crashing
        if not Path(self.token_path).exists():
            logger.error("Missing secrets for Vault.")

        super().__init__(requests.request, self.url)

    def login(self, **kwargs) -> bool:
        """
        Login to Vault
        :raises pyvault.VaultError:
        """
        try:
            vault_token = Path(self.token_path).read_text(encoding="utf-8")
        except FileNotFoundError:
            raise errors.VaultError("Missing secrets for Vault") from None

        return super().login(self.cluster, vault_token)

    def get_secret_from_vault(self, path: str, secret_key: str) -> str:
        """
        Get a secret from vault
        :param path: path to the vault
        :param secret_key: key of the secret
        :raises VaultUnauthorizedException: if the login failed
        :raises VaultError: if the login has not been validated
        :raises VaultForbidden: if the path and secret key access is forbidden
        :return: a secret
        """
        try:
            self.login()
        except errors.VaultError as ve:
            raise VaultUnauthorizedException(str(ve)) from ve

        cmpe_teams = self.get_secret_team(path)  # ex: cmpe-teams
        vault_secret = cmpe_teams[secret_key]  # ex: authorized-teams
        return vault_secret

    def get_terraform_token(self) -> str:
        """
        Fetch the terraform token from the vault
        :raises VaultError:
        :raises VaultForbidden:
        """
        return self.get_secret_from_vault("cmpe-tokens", "cmpe-api-tfe")
