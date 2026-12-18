from pytest import mark, raises
from r_caid.pyvault.errors import VaultError

from ei.cmpe.cmpe_api.config import get_vault_settings
from ei.cmpe.cmpe_api.exceptions import VaultUnauthorizedException
from ei.cmpe.cmpe_api.lib.vault import Vault


class TestVault:
    def test_init(self, clear_get_settings_cache, init_env_file):
        vault = Vault()
        vault_settings = get_vault_settings()
        assert vault.url == vault_settings.url
        assert vault.token_path == "/var/run/secrets/kubernetes.io/serviceaccount/token"
        assert vault.cluster == vault_settings.auth_method

    @mark.skip(reason="Not able to test the login yet")
    def test_login(self):
        # TODO find how to test the login
        pass

    def test_login_token_path_not_found(self, vault):
        with raises(VaultError):
            vault.login()

    @mark.skip(reason="Not able to test the login yet")
    def test_get_secret(self):
        # TODO find how to test the login and the secret fetching
        pass

    def test_get_secret_from_vault_token_path_not_found(self, faker, vault):
        with raises(VaultUnauthorizedException):
            vault.get_secret_from_vault(faker.word(), faker.word())

    def test_get_terraform_token(self, mocker, faker, vault):
        token = faker.password()

        func = mocker.patch("ei.cmpe.cmpe_api.lib.vault.Vault.get_secret_from_vault", return_value=token)

        secret = vault.get_terraform_token()
        assert secret == token
        assert func.call_count == 1
