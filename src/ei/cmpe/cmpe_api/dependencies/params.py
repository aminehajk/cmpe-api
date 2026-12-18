"""
Module for declaring endpoints parameter dependencies
"""

from typing import Annotated

from fastapi import Depends, Query


def q_parameter(q: str | None = Query(description="Search query string", default=None)):
    return q


def q_email_parameter(
    q_email: str | None = Query(
        alias="q[email]", description="Search query string, search element by email", default=None
    ),
):
    return q_email


def q_name_parameter(
    q_name: str | None = Query(
        alias="q[name]", description="Search query string, search element by name", default=None
    ),
):
    return q_name


def pagination_parameters(
    page_number: str | None = Query(
        alias="page[number]", description="Page to get. Defaults to first page if omitted.", default=None
    ),
    page_size: str | None = Query(
        alias="page[size]",
        description="Number of element on a page. Defaults to 20 elements per page if omitted.",
        default=None,
    ),
):
    return {"page_number": page_number, "page_size": page_size}


PaginationParameters = Annotated[dict, Depends(pagination_parameters)]
QParameter = Annotated[str, Depends(q_parameter)]
QEmailParameter = Annotated[str, Depends(q_email_parameter)]
QNameParameter = Annotated[str, Depends(q_name_parameter)]
