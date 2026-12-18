from datetime import datetime, timedelta
from unittest.mock import MagicMock, Mock

import pytest
import requests
from pytest import fixture

from ei.cmpe.cmpe_api.lib.auth.aapi_token_client import AapiTokenClient


class TestAapiTokenClient:
    @fixture
    def mock_kube_token_file(self, tmp_path):
        """Fixture pour créer un fichier token Kubernetes fictif"""
        token_file = tmp_path / "serviceaccount_token"
        token_file.write_text("mock-kube-token-content")
        return str(token_file)

    @fixture
    def mock_response(self):
        """Réponse HTTP simulée de RHSSO"""
        mock_resp = Mock(spec=requests.Response)
        mock_resp.json.return_value = {
            "access_token": "mock-aapi-access-token",
            "expires_in": 300,
            "refresh_expires_in": 1800,
            "refresh_token": "mock-refresh-token",
            "token_type": "Bearer",
            "not-before-policy": 0,
            "session_state": "mock-session-state",
            "scope": "profile email",
        }
        mock_resp.raise_for_status.return_value = None
        return mock_resp

    @fixture
    def client(self, mock_kube_token_file):
        """Client AAPI pré-configuré"""
        return AapiTokenClient(
            sso_token_url="https://sso-ei-rhsso.apps.duat-0it11c-000.cloud.cm-cic.fr/auth/realms/SERVICES/protocol/openid-connect/token",
            scope="v1.str5.api",
            token_path=mock_kube_token_file,
        )

    @fixture(autouse=True)
    def clear_cache(self):
        """Reset du cache du token avant chaque test"""
        AapiTokenClient._token_cache = {"token": None, "expires_at": None}
        yield
        AapiTokenClient._token_cache = {"token": None, "expires_at": None}

    def test_init(self, client):
        """Vérifie l'initialisation correcte du client"""
        assert client.sso_token_url.endswith("/token")
        assert client.scope == "v1.str5.api"
        assert client.token_path is not None

    def test_get_token_success(self, client, mock_response, mock_requests_post):
        """Test de succès de récupération du token"""
        mock_requests_post.return_value = mock_response

        token = client.get_token()

        assert token == "mock-aapi-access-token"

    def test_get_token_cache_mechanism(self, client, mock_response, mock_requests_post):
        """Test que le cache est utilisé pour éviter un second appel"""
        mock_requests_post.return_value = mock_response

        # Premier appel (doit appeler l'API)
        token1 = client.get_token()
        assert mock_requests_post.call_count == 1

        # Second appel (doit utiliser le cache)
        token2 = client.get_token()
        assert mock_requests_post.call_count == 1

        assert token1 == token2

    def test_get_token_with_expired_cache(self, client, mock_response, mock_requests_post):
        """Test que le cache expire après 290s"""
        mock_requests_post.return_value = mock_response

        # Simuler un cache expiré
        AapiTokenClient._token_cache["expires_at"] = datetime.now() - timedelta(seconds=10)

        token = client.get_token()

        # L'appel API doit être renouvelé
        assert mock_requests_post.call_count == 1

        assert token == "mock-aapi-access-token"

    def test_get_token_with_invalid_response(self, client, mock_requests_post):
        """Test que le token est None si la réponse est invalide"""
        mock_resp = Mock(spec=requests.Response)
        mock_resp.json.return_value = {}
        mock_resp.raise_for_status.return_value = None
        mock_requests_post.return_value = mock_resp

        token = client.get_token()

        assert token is None

    def test_get_token_with_http_error(self, client, mock_requests_post):
        """Test que le token est None en cas d'erreur HTTP"""
        mock_resp = Mock(spec=requests.Response)
        mock_resp.status_code = 401
        mock_resp.reason = "Unauthorized"
        mock_resp.raise_for_status.side_effect = requests.exceptions.HTTPError(mock_resp)
        mock_requests_post.return_value = mock_resp

        token = client.get_token()

        assert token is None

    def test_fetch_from_file_success(self, client, mock_kube_token_file):
        """Test lecture du token Kubernetes"""
        token = client._fetch_from_file()
        assert token == "mock-kube-token-content"

    def test_fetch_from_file_not_found(self, client, monkeypatch):
        """Test que l'erreur est levée si le fichier n'existe pas"""
        # Simuler que le fichier n'existe pas
        monkeypatch.setattr("pathlib.Path.exists", Mock(return_value=False))

        with pytest.raises(FileNotFoundError):
            client._fetch_from_file()

    def test_get_token_from_cache_when_available(self, client, mock_requests_post, mock_response):
        """Test que le token est retourné depuis le cache s'il est valide"""
        mock_requests_post.return_value = mock_response

        # Popule le cache
        client._token_cache["token"] = "cached-token"
        client._token_cache["expires_at"] = datetime.now() + timedelta(seconds=100)

        # Récupère le token
        token = client.get_token()

        # L'API ne doit pas être appelée
        assert mock_requests_post.call_count == 0
        assert token == "cached-token"

    def test_get_token_fails_gracefully(self, client, monkeypatch):
        """Test que le token est None même si une exception est levée"""
        monkeypatch.setattr("pathlib.Path.read_text", MagicMock(side_effect=Exception("Disk full")))

        token = client.get_token()

        assert token is None
        # Vérifie que le cache est mis à jour pour éviter les appels répétés
        # Le cache doit avoir une date d'expiration après le premier échec
        assert AapiTokenClient._token_cache["expires_at"] is not None
        assert AapiTokenClient._token_cache["expires_at"] > datetime.now() - timedelta(seconds=100)
