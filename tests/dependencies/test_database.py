"""
Test module for database related dependencies
"""

from ei.cmpe.cmpe_api.dependencies.database import get_db


def test_get_db():
    s = next(get_db())
    assert s

    engine = s.bind
    url = engine.url
    dialect = engine.dialect

    assert not engine.echo
    assert url.database == "CMPE_MAIN_NI"
    assert url.host == "localhost"
    assert url.port == 2201
    assert url.password == "cmpeapi123"
    assert url.username == "user"
    assert url.drivername == "mssql+pyodbc"
    assert dialect.name == "mssql"
