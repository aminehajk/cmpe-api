from pytest import fixture

from ei.cmpe.cmpe_api.lib import Vault


@fixture
def vault(clear_get_settings_cache, init_env_file) -> Vault:
    yield Vault()


@fixture
def mock_vault_login(faker, mocker):
    func = mocker.patch("ei.cmpe.cmpe_api.lib.vault.Vault.login", return_value=True)
    yield func


@fixture
def mock_vault_get_secret_from_vault(faker, mocker):
    func = mocker.patch("ei.cmpe.cmpe_api.lib.vault.Vault.get_secret_from_vault", return_value=faker.password())
    yield func
