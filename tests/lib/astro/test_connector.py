from typing import Dict, List

from pytest import fixture, raises

from ei.cmpe.cmpe_api.config import get_astro_settings, get_rhbk_settings
from ei.cmpe.cmpe_api.exceptions.astro import AstroUserBadFormatError, AstroUserNotFoundException
from ei.cmpe.cmpe_api.lib.astro.connector import AstroConnector
from ei.cmpe.cmpe_api.lib.auth.aapi_token_client import AapiTokenClient


class TestAstroConnector:
    @fixture
    def payload(self, faker) -> List[Dict]:
        first_name = faker.first_name()
        last_name = faker.last_name().upper()
        persoid = (last_name[:6] + first_name[:2]).upper()
        origin_code = faker.bothify("#?##").upper()
        opening_date = faker.date_time()
        closing_date = faker.date_time()

        yield [
            {
                "persoId": persoid,
                "lastName": last_name,
                "firstName": first_name,
                "roleCode": "MBREXT",
                "structure": {
                    "identifier": 1745,
                    "label": "CATALOGUE INFRASTRUCTURES CLOUD",
                    "originCode": origin_code,
                    "typology": "INFO",
                    "structureType": "ORG",
                },
                "openingDate": opening_date.strftime("%Y-%m-%dT%H:%M:%SZ"),
                "closingDate": closing_date.strftime("%Y-%m-%dT%H:%M:%SZ"),
            }
        ]

    @fixture
    def payload_manager(self, faker) -> List[Dict]:
        first_name = faker.first_name()
        last_name = faker.last_name().upper()
        persoid = (last_name[:6] + first_name[:2]).upper()
        origin_code = faker.bothify("#?##").upper()
        opening_date = faker.date_time()
        closing_date = faker.date_time()
        identifier = faker.random_int()
        label = faker.company()
        typology = faker.bothify("####")
        structure_type = faker.company_suffix()

        yield [
            {
                "persoId": persoid,
                "lastName": last_name,
                "firstName": first_name,
                "roleCode": "MBRINT",
                "structure": {
                    "identifier": identifier,
                    "label": label,
                    "originCode": origin_code,
                    "typology": typology,
                    "structureType": structure_type,
                },
                "openingDate": opening_date,
                "closingDate": closing_date,
            },
            {
                "persoId": persoid,
                "lastName": last_name,
                "firstName": first_name,
                "roleCode": "RESP",
                "structure": {
                    "identifier": identifier,
                    "label": label,
                    "originCode": origin_code,
                    "typology": typology,
                    "structureType": structure_type,
                },
                "openingDate": opening_date,
                "closingDate": closing_date,
            },
        ]

    @fixture
    def mock_aapi_token(self, monkeypatch):
        """Simule un token AAPI valide"""
        AapiTokenClient._token_cache = {"token": "mock-aapi-token", "expires_at": None}
        yield AapiTokenClient._token_cache["token"]
        AapiTokenClient._token_cache = {"token": None, "expires_at": None}

    def test_init(self, clear_get_settings_cache, init_env_file):
        astro = AstroConnector()
        assert astro.root_url == get_astro_settings().url

    def test_init_uses_services_url(self, clear_get_settings_cache, init_env_file, monkeypatch):
        """Vérifie que le connecteur utilise l'URL des Services pour le token AAPI"""
        # 1. Utiliser RHKB settings au lieu de Rhsso settings
        rhbk_url = get_rhbk_settings().url
        services_url = get_rhbk_settings().services_url

        # Les assertions restent valides grâce au property @property def services_url
        assert "/realms/APPS" in rhbk_url
        assert "/realms/SERVICES" in services_url
        assert rhbk_url != services_url

    def test_headers_includes_authorization_token(self, mock_aapi_token, astro_connector):
        """Vérifie que les headers incluent l'en-tête Authorization Bearer"""
        headers = astro_connector.headers

        assert "Authorization" in headers
        assert headers["Authorization"].startswith("Bearer ")
        assert headers["Authorization"].split()[1] == "mock-aapi-token"

    def test_headers_without_token(self, monkeypatch, astro_connector):
        """Vérifie que les headers sont retournés même sans token AAPI"""
        # Simule un token AAPI None
        AapiTokenClient._token_cache = {"token": None, "expires_at": None}

        headers = astro_connector.headers

        # Les headers doivent exister, mais sans Authorization
        assert "Authorization" not in headers or headers.get("Authorization") is None

    def test_headers_includes_euro_info_user_identity_when_context_set(self, mock_aapi_token, astro_connector):
        """
        Vérifie que le header EuroInfo-UserIdentity est ajouté quand un token
        utilisateur est présent dans astro_user_token_ctx.
        Ce header est utilisé par Astro pour identifier l'utilisateur appelant
        (voir doc PIXIS 0990065313).
        """
        from ei.cmpe.cmpe_api.lib.astro.connector import astro_user_token_ctx

        user_token = "user-bearer-jwt-token"
        astro_user_token_ctx.set(user_token)

        try:
            headers = astro_connector.headers
            assert "EuroInfo-UserIdentity" in headers
            assert headers["EuroInfo-UserIdentity"] == user_token
        finally:
            astro_user_token_ctx.set(None)

    def test_headers_excludes_euro_info_user_identity_when_context_empty(self, mock_aapi_token, astro_connector):
        """
        Vérifie qu'EuroInfo-UserIdentity est absent des headers si le contexte
        ne contient pas de token utilisateur (valeur par défaut None).
        """
        from ei.cmpe.cmpe_api.lib.astro.connector import astro_user_token_ctx

        astro_user_token_ctx.set(None)

        headers = astro_connector.headers

        assert "EuroInfo-UserIdentity" not in headers

    def test_check_persoid_valid(self, faker):
        persoid = faker.word()[:8].upper()
        assert AstroConnector.check_persoid(persoid) is None

    def test_check_persoid_fail(self, faker):
        persoid = "fakepersoid"

        with raises(AstroUserBadFormatError):
            AstroConnector.check_persoid(persoid)

    def test_get_user(self, faker, mock_requests_get, payload, astro_connector, mock_aapi_token):
        mock_requests_get.return_value.json.return_value = payload

        expected_persoid = payload[0]["persoId"]
        expected_team_origin_code = payload[0]["structure"].get("originCode")

        user = astro_connector.get_user(expected_persoid)

        assert user.persoid == expected_persoid
        assert len(user.teams) == 1
        assert user.teams[0].code == expected_team_origin_code
        assert not user.teams[0].manager
        assert user.teams[0].external
        assert user.teams[0].official_team

        # Vérifie que le token AAPI a été utilisé dans la requête
        # (Cela dépendra de la manière dont tu mocks requests.get)
        call_args = mock_requests_get.call_args
        assert "headers" in call_args.kwargs
        assert "Authorization" in call_args.kwargs["headers"]

    def test_get_user_info_manager(self, faker, mock_requests_get, payload_manager, astro_connector, mock_aapi_token):
        mock_requests_get.return_value.json.return_value = payload_manager

        expected_persoid = payload_manager[0]["persoId"]
        expected_team_origin_code = payload_manager[0]["structure"].get("originCode")

        user = astro_connector.get_user(expected_persoid)

        assert user.persoid == expected_persoid
        assert len(user.teams) == 1
        assert user.teams[0].code == expected_team_origin_code
        assert user.teams[0].manager
        assert not user.teams[0].external

    def test_get_user_persoid_too_long(self, astro_connector):
        persoid = "USERTOOLONG"
        with raises(AstroUserBadFormatError):
            astro_connector.get_user(persoid)

    def test_get_user_info_persoid_too_short(self, astro_connector):
        persoid = "USER2"
        with raises(AstroUserBadFormatError):
            astro_connector.get_user(persoid)

    def test_get_user_info_persoid_not_found(self, mock_requests_get, astro_connector, mock_aapi_token):
        mock_requests_get.return_value.status_code = 200
        mock_requests_get.return_value.json.return_value = []

        persoid = "NOTFOUND"
        with raises(AstroUserNotFoundException):
            astro_connector.get_user(persoid)

    def test_get_structure_from_origin_code(
        self, mock_requests_get, faker, astro_structure_from_origin_code_json, astro_connector
    ):
        mock_requests_get.return_value.json.return_value = astro_structure_from_origin_code_json
        data = astro_connector.get_structure_from_origin_code(faker.word(), faker.word())
        assert data == astro_structure_from_origin_code_json

    def test_parse_payload_one_team(self, payload):
        expected_persoid = payload[0]["persoId"]
        expected_team_origin_code = payload[0]["structure"].get("originCode")

        user = AstroConnector.parse_payload(payload)

        assert user.persoid == expected_persoid
        assert len(user.teams) == 1
        assert user.teams[0].code == expected_team_origin_code
        assert not user.teams[0].manager
        assert user.teams[0].external
        assert user.teams[0].official_team

    def test_parse_payload_one_team_manager(self, payload_manager):
        expected_persoid = payload_manager[0]["persoId"]
        expected_team_origin_code = payload_manager[0]["structure"].get("originCode")

        user = AstroConnector.parse_payload(payload_manager)

        assert user.persoid == expected_persoid
        assert len(user.teams) == 1
        assert user.teams[0].code == expected_team_origin_code
        assert user.teams[0].manager
        assert not user.teams[0].external

    # -------------------------------------------------------------------------
    # Fixtures for manager/sub-team scenarios
    # -------------------------------------------------------------------------

    @fixture
    def payload_member_and_resp_manager(self, faker) -> dict:
        """MBRINT of team A + RESP of a distinct management structure B."""
        persoid = faker.bothify("????????").upper()
        member_code = faker.bothify("#?##").upper()
        resp_identifier = faker.random_int(min=1000, max=9999)
        resp_code = faker.bothify("#?##").upper()

        yield {
            "persoid": persoid,
            "member_code": member_code,
            "resp_identifier": resp_identifier,
            "resp_code": resp_code,
            "payload": [
                {
                    "persoId": persoid,
                    "roleCode": "MBRINT",
                    "structure": {
                        "identifier": faker.random_int(),
                        "originCode": member_code,
                        "label": "Member Team",
                        "typology": "INFO",
                        "structureType": "ORG",
                    },
                },
                {
                    "persoId": persoid,
                    "roleCode": "RESP",
                    "structure": {
                        "identifier": resp_identifier,
                        "originCode": resp_code,
                        "label": "Management Structure",
                        "typology": "INFO",
                        "structureType": "ORG",
                    },
                },
            ],
        }

    # -------------------------------------------------------------------------
    # parse_payload — managed_teams parameter
    # -------------------------------------------------------------------------

    def test_parse_payload_with_managed_teams_adds_new_team(self, payload):
        """parse_payload merges managed_teams entries absent from structuresOfUser."""
        new_code = "NEWT"
        managed = [{"originCode": new_code, "state": "active"}]

        user = AstroConnector.parse_payload(payload, managed_teams=managed)

        assert new_code in user.get_team_names()

    def test_parse_payload_managed_team_does_not_overwrite_existing(self, payload):
        """An entry in managed_teams whose code already exists is silently skipped."""
        existing_code = payload[0]["structure"]["originCode"]
        managed = [{"originCode": existing_code, "state": "active"}]

        user = AstroConnector.parse_payload(payload, managed_teams=managed)

        assert sum(1 for t in user.teams if t.code == existing_code) == 1

    def test_parse_payload_managed_team_has_no_special_flags(self, payload):
        """Sub-teams injected via managed_teams carry no member/manager flags."""
        new_code = "MGDT"
        managed = [{"originCode": new_code, "state": "active"}]

        user = AstroConnector.parse_payload(payload, managed_teams=managed)

        managed_team = next(t for t in user.teams if t.code == new_code)
        assert not managed_team.official_team
        assert not managed_team.manager
        assert not managed_team.external

    def test_parse_payload_without_managed_teams_unchanged(self, payload):
        """Calling parse_payload without managed_teams keeps existing behaviour."""
        user_with = AstroConnector.parse_payload(payload, managed_teams=[])
        user_without = AstroConnector.parse_payload(payload)

        assert user_with.get_team_names() == user_without.get_team_names()

    # -------------------------------------------------------------------------
    # get_sub_child_structures
    # -------------------------------------------------------------------------

    def test_get_sub_child_structures_returns_only_active(self, mock_requests_get, astro_connector, mock_aapi_token):
        """Only entries with state == 'active' are returned."""
        mock_requests_get.return_value.json.return_value = [
            {"originCode": "ACTV", "state": "active"},
            {"originCode": "CLSD", "state": "closed"},
            {"originCode": "INAC", "state": "inactive"},
        ]

        result = astro_connector.get_sub_child_structures(1234)

        assert len(result) == 1
        assert result[0]["originCode"] == "ACTV"

    def test_get_sub_child_structures_empty_response(self, mock_requests_get, astro_connector, mock_aapi_token):
        """An empty Astro response yields an empty list."""
        mock_requests_get.return_value.json.return_value = []

        result = astro_connector.get_sub_child_structures(9999)

        assert result == []

    def test_get_sub_child_structures_calls_url_with_identifier(
        self, mock_requests_get, astro_connector, mock_aapi_token
    ):
        """The HTTP call URL embeds the structure identifier and the expected path segment."""
        identifier = 5678
        mock_requests_get.return_value.json.return_value = []

        astro_connector.get_sub_child_structures(identifier)

        call_url = mock_requests_get.call_args.kwargs["url"]
        assert str(identifier) in call_url
        assert "subChildStructures" in call_url

    # -------------------------------------------------------------------------
    # get_user — integration of RESP + subChildStructures
    # -------------------------------------------------------------------------

    def test_get_user_without_resp_makes_single_request(
        self, mock_requests_get, payload, astro_connector, mock_aapi_token
    ):
        """A user with no RESP role triggers exactly one HTTP request."""
        mock_requests_get.return_value.json.return_value = payload

        astro_connector.get_user(payload[0]["persoId"])

        assert mock_requests_get.call_count == 1

    def test_get_user_resp_triggers_sub_child_fetch(
        self, mock_requests_get, payload_member_and_resp_manager, astro_connector, mock_aapi_token
    ):
        """A RESP entry causes a second HTTP call to subChildStructures."""
        from unittest.mock import MagicMock

        first = MagicMock()
        first.json.return_value = payload_member_and_resp_manager["payload"]
        second = MagicMock()
        second.json.return_value = []
        mock_requests_get.side_effect = [first, second]

        astro_connector.get_user(payload_member_and_resp_manager["persoid"])

        assert mock_requests_get.call_count == 2

    def test_get_user_resp_sub_teams_added_to_result(
        self, mock_requests_get, payload_member_and_resp_manager, astro_connector, mock_aapi_token
    ):
        """Active sub-teams from subChildStructures appear in the returned AstroUser."""
        from unittest.mock import MagicMock

        sub_code = "SUB1"
        first = MagicMock()
        first.json.return_value = payload_member_and_resp_manager["payload"]
        second = MagicMock()
        second.json.return_value = [{"originCode": sub_code, "state": "active"}]
        mock_requests_get.side_effect = [first, second]

        user = astro_connector.get_user(payload_member_and_resp_manager["persoid"])

        team_codes = user.get_team_names()
        assert payload_member_and_resp_manager["member_code"] in team_codes
        assert sub_code in team_codes

    def test_get_user_resp_inactive_sub_teams_excluded(
        self, mock_requests_get, payload_member_and_resp_manager, astro_connector, mock_aapi_token
    ):
        """Inactive sub-teams from subChildStructures are not added to the user."""
        from unittest.mock import MagicMock

        inactive_code = "INAC"
        first = MagicMock()
        first.json.return_value = payload_member_and_resp_manager["payload"]
        second = MagicMock()
        second.json.return_value = [{"originCode": inactive_code, "state": "closed"}]
        mock_requests_get.side_effect = [first, second]

        user = astro_connector.get_user(payload_member_and_resp_manager["persoid"])

        assert inactive_code not in user.get_team_names()

    def test_get_user_sub_child_404_is_ignored(
        self, mock_requests_get, payload_member_and_resp_manager, astro_connector, mock_aapi_token
    ):
        """A 404 on subChildStructures (leaf node) is silently ignored — member team is still returned."""
        import requests
        from unittest.mock import MagicMock

        first = MagicMock()
        first.json.return_value = payload_member_and_resp_manager["payload"]

        not_found = MagicMock()
        not_found.status_code = 404
        http_404 = requests.exceptions.HTTPError(response=not_found)
        mock_requests_get.side_effect = [first, http_404]

        user = astro_connector.get_user(payload_member_and_resp_manager["persoid"])

        assert payload_member_and_resp_manager["member_code"] in user.get_team_names()

    def test_get_user_sub_child_non_404_error_propagates(
        self, mock_requests_get, payload_member_and_resp_manager, astro_connector, mock_aapi_token
    ):
        """A non-404 HTTP error on subChildStructures propagates to the caller."""
        import requests
        from unittest.mock import MagicMock

        first = MagicMock()
        first.json.return_value = payload_member_and_resp_manager["payload"]

        server_error = MagicMock()
        server_error.status_code = 500
        http_500 = requests.exceptions.HTTPError(response=server_error)
        mock_requests_get.side_effect = [first, http_500]

        with raises(requests.exceptions.HTTPError):
            astro_connector.get_user(payload_member_and_resp_manager["persoid"])
