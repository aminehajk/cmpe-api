"""
Module for the definition of utility functions
"""

from collections.abc import Sequence
from typing import Any

from fastapi import HTTPException, Response
from fastapi.responses import JSONResponse
from fastapi_pagination import Page
from loguru import logger
from requests import Response as RequestsResponse
from requests.exceptions import HTTPError

from ei.cmpe.cmpe_api.orm.types import ProjectTypeEnum


def build_form_element(
    name: str, element_type: str, required: bool, default: Any, values: list[Any]
) -> tuple[str, Any]:
    """
    Build an element of the form to send to user for filling
    :param name: name of the element
    :param element_type: type of the element
    :param required: indicate if the element is required
    :param default: default value, or None
    :param values: list of value, or None
    :return: a string, the project name created
    """
    if required:
        value_str = f"A {element_type} is required here."
    else:
        value_str = f"An optional {element_type}."
        if default:
            value_str += f" Default value is : {default}."

    if values:
        value_str += f" Accepted values are: {values}."

    return name, value_str


def build_form(template: list[dict[str, Any]]) -> dict[str, Any]:
    """
    Build a form to send to user for filling
    :param template: form often from a tool
    :return: a string, the project name created
    """
    data = {}
    for template_var in template:
        element_name, element_detail = build_form_element(
            template_var.get("name"),  # type: ignore[arg-type]
            template_var.get("type"),  # type: ignore[arg-type]
            template_var.get("required"),  # type: ignore[arg-type]
            template_var.get("default"),
            template_var.get("values"),  # type: ignore[arg-type]
        )
        data.update({element_name: element_detail})
    return data


def build_project_name(
    project_type: ProjectTypeEnum,
    responsible_team_name: str,
    responsible_robin_name: str,
    suffix: str,
) -> str:
    """
    Build a project name, based on various parameters
    :param project_type:
    :param responsible_team_name:
    :param responsible_robin_name:
    :param suffix:
    :return: a string, the project name created
    """
    if project_type in {ProjectTypeEnum.TEAM, ProjectTypeEnum.DEVSERVER}:
        prefix = "T-"
        project_name = prefix + responsible_team_name + "-" + suffix
    else:
        prefix = "R-"
        project_name = prefix + responsible_robin_name + "-" + suffix

    return project_name


def build_variable_key(service: str, name: str) -> str:
    """
    Build a workspace variable key
    :param service: service from which the workspace variable originated
    :param name: name of the variable
    :return: key of the workspace variable
    """
    return f"{service}_{name}"


def handle_json_response(resp: JSONResponse) -> None:
    """
    Handle errors based on the response status code.
    - If the response status code indicates a client or server error, raise an HTTPException.

    :param resp: The JSONResponse object.
    :raises HTTPException: If the response indicates a client or server error.
    """
    # Check for client errors (4xx)
    if 400 <= resp.status_code < 500:
        detail = f"Client Error: {resp.status_code} - {resp.body.decode() if resp.body else 'No body'}"  # type: ignore[union-attr]
        logger.error(f"Client Error: {detail}")
        raise HTTPException(status_code=resp.status_code, detail=detail)

    # Check for server errors (5xx)
    if 500 <= resp.status_code < 600:
        detail = f"Server Error: {resp.status_code} - {resp.body.decode() if resp.body else 'No body'}"  # type: ignore[union-attr]
        logger.error(f"Server Error: {detail}")
        raise HTTPException(status_code=resp.status_code, detail=detail)


def handle_response(resp: JSONResponse | RequestsResponse) -> None:
    """
    Checks the type of response and applies appropriate handling.

    :param resp: The response to check (can be a JSONResponse or a RequestsResponse).
    :raises HTTPError: If the response is a RequestsResponse and raise_for_status fails.
    :raises ValueError: If the response is a JSONResponse with an HTTP error code.
    """
    if isinstance(resp, RequestsResponse):
        try:
            resp.raise_for_status()  # Raise an exception for HTTP error codes
        except HTTPError as http_err:
            logger.error(f"HTTP error occurred: {http_err}")
            logger.error(f"Response text: {resp.text}")
            raise
    elif isinstance(resp, JSONResponse):
        handle_json_response(resp)


def set_pagination_headers(response: Response, page: Page) -> Response:
    response.headers["EuroInfo-NumberOfItems"] = str(page.total)
    response.headers["EuroInfo-NumberOfPages"] = str(page.pages)

    return response


def paginate_response(response: Response, result: Page | Sequence) -> list:
    if isinstance(result, Page):
        response.headers["EuroInfo-NumberOfItems"] = str(result.total)
        response.headers["EuroInfo-NumberOfPages"] = str(result.pages)
        return list(result.items)
    items = list(result)
    response.headers["EuroInfo-NumberOfItems"] = str(len(items))
    response.headers["EuroInfo-NumberOfPages"] = "1"
    return items
