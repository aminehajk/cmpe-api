"""
Test module of DatabaseHandler
"""

from pydantic import BaseModel
from pytest import fixture, raises

from ei.cmpe.cmpe_api.handlers.generic import DatabaseHandler


class TestDatabaseHandler:
    @fixture
    def handler(self, session) -> DatabaseHandler:
        yield DatabaseHandler(session)

    @fixture
    def schema(self, faker) -> BaseModel:
        class Schema(BaseModel):
            name: str

        yield Schema(name=faker.name())

    def test_init(self, session):
        handler = DatabaseHandler(session)
        assert handler.session == session

    def test_create_in_db(self, handler, schema):
        with raises(NotImplementedError):
            handler.create_in_db(schema)

    def test_delete_in_db(self, handler, schema):
        with raises(NotImplementedError):
            handler.delete_in_db(schema)

    def test_fetch_in_db(self, handler):
        with raises(NotImplementedError):
            handler.fetch_in_db()

    def test_get_in_db(self, handler):
        with raises(NotImplementedError):
            handler.get_in_db()

    def test_update_in_db(self, faker, handler, schema):
        with raises(NotImplementedError):
            handler.update_in_db(faker.random_int(), schema)
