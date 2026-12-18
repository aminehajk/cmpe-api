"""
Module for the definition of DatabaseHandler
"""

from collections.abc import Sequence
from typing import Any

from fastapi import HTTPException, status
from fastapi_pagination import Page
from pydantic import BaseModel
from sqlalchemy.orm import Session

from ei.cmpe.cmpe_api.orm.models.base import Base


class DatabaseHandler:
    """
    Generic class for database handling and processes
    """

    def __init__(self, session: Session):
        self.session = session

    @classmethod
    def raise_not_found(cls, entity: Any | None = None, message: str = "Entity not found") -> None:
        """
        Raise a HTTPException 404 not found if no artifact is passed
        :param entity: entity to validate presence
        :param message: message to fill the HTTPException
        :raises: HTTPException with 404 code if entity is None
        """
        if not entity:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=message)

    def create_in_db(self, schema: BaseModel) -> Base:
        """
        Create a new object, return its equivalent from the orm models
        :param schema: Pydantic schema representing the entity to create
        :return: the orm entity created
        """
        raise NotImplementedError()

    def delete_in_db(self, *args, **kwargs) -> None:
        """
        Delete an entity from the database
        """
        raise NotImplementedError()

    def fetch_in_db(self, *args, **kwargs) -> Sequence[Base] | Page:
        """
        Fetch entities from the database
        :return: list of orm entities
        """
        raise NotImplementedError()

    def get_in_db(self, *args, **kwargs) -> Base:
        """
        Get one entity from the database
        :return: an orm entity
        """
        raise NotImplementedError()

    def update_in_db(self, entity_id: Any, schema: BaseModel) -> Base:
        """
        Update an entity in the database
        :return: the orm entity updated
        """
        raise NotImplementedError()
