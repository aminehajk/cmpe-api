"""
Test module of ServiceHandler
"""

from fastapi import HTTPException
from pytest import fail, raises

from ei.cmpe.cmpe_api.lib import CustomParams
from ei.cmpe.cmpe_api.schemas import ServiceVariable


class TestServiceHandler:
    def test_check_if_team_allowed_success(self, user, service_in_db, team_to_service_in_db, service_handler):
        try:
            assert service_handler.check_if_team_allowed(service_in_db, user.teams)
        except Exception as e:
            fail(f"Unexpected exception : {e}")

    def test_check_if_team_allowed_failure(self, faker, user, service_in_db, service_handler):
        user.teams = [faker.random_int()]
        with raises(HTTPException):
            service_handler.check_if_team_allowed(service_in_db, user.teams)

    def test_check_if_team_owner_success(self, user, service_in_db, service_handler):
        try:
            service_handler.check_if_team_owner(service_in_db, user.teams)
        except Exception as e:
            fail(f"Unexpected exception : {e}")

    def test_check_if_team_owner_failure(self, faker, user, service_in_db, service_handler):
        user.teams = [faker.random_int()]
        with raises(HTTPException):
            service_handler.check_if_team_owner(service_in_db, user.teams)

    def test_check_user_allowed_failure(self, faker, user, service_in_db, service_handler):
        user.teams = [faker.random_int()]
        with raises(HTTPException):
            service_handler.check_user_allowed(service_in_db, user)

    def test_check_user_allowed_success(self, user, service_in_db, service_handler):
        service = service_handler.check_user_allowed(service_in_db, user)
        assert service == service_in_db

    def test_get_all_user_allowed_services(self, user, service_in_db, service_handler):
        services = service_handler.get_user_allowed_services(user)
        assert services
        assert len(services) > 0

    def test_fetch_user_services(self, user, service_in_db, service_handler):
        params = CustomParams(size=10, page=1)
        services = service_handler.fetch_user_services(params=params, user=user)
        assert services
        assert len(services.items) > 0
        assert service_in_db in services.items

    def test_fetch_user_services_empty(self, user, service_handler):
        params = CustomParams(size=10, page=1)
        services = service_handler.fetch_user_services(params=params, user=user)
        assert not services.items

    def test_fetch_user_services_name(self, user, service_in_db, service_handler):
        params = CustomParams(size=10, page=1)
        services = service_handler.fetch_user_services(params, user, name=service_in_db.name)
        assert services
        assert len(services.items) > 0
        assert service_in_db in services.items

    def test_fetch_user_services_service_category(self, user, service_in_db, service_handler):
        params = CustomParams(size=10, page=1)
        services = service_handler.fetch_user_services(params, user, service_category=service_in_db.category)
        assert services
        assert len(services.items) > 0
        assert service_in_db in services.items

    def test_fetch_user_services_platform(self, user, service_in_db, service_handler):
        params = CustomParams(size=10, page=1)
        services = service_handler.fetch_user_services(params, user, platform=service_in_db.platform)
        assert services
        assert len(services.items) > 0
        assert service_in_db in services.items

    def test_get_form(self, user, service_in_db, service_handler):
        form = service_handler.get_form(user, service_in_db.id)
        assert form == [ServiceVariable(**item) for item in service_in_db.input_form]

    def test_get_user_service(self, user, service_in_db, team_to_service_in_db, service_handler):
        service = service_handler.get_user_service(service_in_db.id, user)
        assert service == service_in_db

    def test_get_user_service_not_allowed(self, faker, user, service_in_db, service_handler):
        user.teams = [faker.random_int()]
        with raises(HTTPException):
            service_handler.get_user_service(service_in_db.id, user)

    def test_get_user_service_from_name(self, user, service_in_db, team_to_service_in_db, service_handler):
        service = service_handler.get_user_service_from_name(service_in_db.name, user)
        assert service == service_in_db

    def test_get_user_service_from_name_not_allowed(self, faker, user, service_in_db, service_handler):
        user.teams = [faker.random_int()]
        with raises(HTTPException):
            service_handler.get_user_service_from_name(service_in_db.name, user)
