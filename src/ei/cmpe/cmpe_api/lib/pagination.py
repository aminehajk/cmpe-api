from fastapi_pagination import Params
from pydantic import ConfigDict, Field


class CustomParams(Params):
    """
    Custom pagination parameters with renamed fields.

    Attributes:
        size (int | None): Number of items per page. none means no pagination (return all rows).
        page (int): The page number to retrieve. Defaults to 1.
    """

    size: int | None = Field(None, alias="page_size", ge=1)
    page: int = Field(1, alias="page_number", ge=1)

    model_config = ConfigDict(populate_by_name=True)
