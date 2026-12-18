from abc import ABC, abstractmethod
from collections.abc import Sequence
from typing import Any, Generic, TypeVar, get_args

from fastapi_pagination import Page
from sqlalchemy import Select
from sqlalchemy.orm import Session

from ei.cmpe.cmpe_api.orm.models.base import Base

Model = TypeVar("Model", bound=Base)


class CRUD(ABC, Generic[Model]):
    """
    Abstract CRUD class with methods and abstract methods to
    Create, Read, Update, Delete (CRUD).
    """

    def __init__(self, session: Session):
        self.session = session

    def _add_filters(self, query: Select, **kwargs) -> Select:
        model_cls = get_args(self.__orig_bases__[0])[0]  # type: ignore[attr-defined]

        if "query" in kwargs:
            kwargs.pop("query")  # Remove preventively query kwarg

        for k, v in kwargs.items():
            if v is not None:
                query = query.where(model_cls.__table__.columns[k] == v)
        return query

    @abstractmethod
    def add(self, *args, **params) -> Model:
        """
        Create and add an entity to the session / database
        Need to be committed afterward
        """
        raise NotImplementedError()

    def delete(self, instance: Any) -> None:
        """
        Delete an entity from the database
        Need to be committed afterward
        """
        self.session.delete(instance)

    @abstractmethod
    def fetch(self, *args, **kwargs) -> Sequence[Model] | Page:
        """
        Fetch a list of entities from the database
        """
        raise NotImplementedError()

    @abstractmethod
    def get(self, *args, **kwargs) -> Model | None:
        """
        Get one entity or none from the database
        """
        raise NotImplementedError()

    def commit(self) -> None:
        """
        Commit the transaction of the session
        """
        self.session.commit()

    def flush(self) -> None:
        """
        Flush all the object changes to the database
        """
        self.session.flush()

    def rollback(self) -> None:
        """
        Rollback the transaction of the session
        """
        self.session.rollback()
