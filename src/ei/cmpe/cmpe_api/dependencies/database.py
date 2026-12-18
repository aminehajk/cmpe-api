"""
Module for declaring database dependencies
"""

from collections.abc import Generator

from ei.cmpe.cmpe_api.lib import Session


def get_db() -> Generator[Session, None, None]:  # type: ignore[valid-type]
    """
    Create a SQLAlchemy session to be used as dependencies
    """
    db = Session()
    try:
        yield db
    finally:
        db.close()
