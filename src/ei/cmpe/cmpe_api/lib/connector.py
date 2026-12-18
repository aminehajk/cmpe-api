"""
Module of definition of an abstract Connector that will be used
for Artifactory, Astro, Terraform...
"""

from typing import Any, BinaryIO

import requests
from fastapi.responses import JSONResponse
from loguru import logger

from ei.cmpe.cmpe_api.utils import handle_response


class Connector:
    def __init__(self, url: str):
        self.root_url = url

    @property
    def headers(self) -> dict:
        return {}

    def _build_headers(self, headers: dict | None = None) -> dict | None:
        return headers or self.headers

    def _build_url(self, url: str | None = None) -> str:
        complete_url = self.root_url
        if url:
            complete_url += url
        logger.debug(f"complete_url '{complete_url}'")
        return complete_url

    def delete(self, url: str | None = None, headers: dict | None = None) -> requests.Response | JSONResponse:
        headers = self._build_headers(headers)
        url = self._build_url(url)

        resp = requests.delete(url=url, headers=headers)
        handle_response(resp)
        return resp

    def get(
        self,
        url: str | None = None,
        params: Any | None = None,
        headers: dict | None = None,
        stream: bool | None = None,
        full_url: bool = False,
    ) -> requests.Response | JSONResponse:
        """
        :param url:
        :param params:
        :param headers:
        :param stream:
        :param full_url: boolean indicator in order to use the full url (True) or to build the url (False)
        """
        headers = self._build_headers(headers)
        if not full_url:
            url = self._build_url(url)

        logger.debug(f"url: '{url}'")
        logger.debug(f"params: '{params}'")
        logger.debug(f"headers: '{headers}'")
        resp = requests.get(url=url, params=params, headers=headers, stream=stream)  # type: ignore[arg-type]
        logger.debug(f"resp: '{resp}'")
        handle_response(resp)
        return resp

    def patch(
        self,
        url: str | None = None,
        headers: dict | None = None,
        data: Any | None = None,
        json: dict | None = None,
    ):
        headers = self._build_headers(headers)
        url = self._build_url(url)

        resp = requests.patch(url=url, data=data, json=json, headers=headers)
        handle_response(resp)
        return resp

    def post(
        self,
        url: str | None = None,
        headers: dict | None = None,
        data: Any | None = None,
        json: dict | None = None,
        files: dict[str, BinaryIO] | None = None,
    ) -> requests.Response | JSONResponse:
        headers = self._build_headers(headers)
        url = self._build_url(url)
        resp = requests.post(url=url, data=data, json=json, files=files, headers=headers)
        handle_response(resp)
        return resp

    def put(
        self,
        url: str | None = None,
        headers: dict | None = None,
        data: Any | None = None,
        json: dict | None = None,
        params: dict | None = None,
        files: dict[str, BinaryIO] | None = None,
        ignore_root_url: bool = False,
    ) -> requests.Response | JSONResponse:
        """
        Send a PUT web request
        :param url: url to call or to reformatted with root url before call
        :param headers: headers of the query
        :param data: data of the query
        :param json: data to format to json of the query
        :param files: files to send in the query
        :param ignore_root_url: if True, the url is used as it is and not reformatted with root url
        """
        headers = self._build_headers(headers)
        if not ignore_root_url:
            url = self._build_url(url)
        if files is not None and headers is not None:
            headers = dict(headers)
            headers.pop("Content-Type", None)

        resp = requests.put(
            url=url,
            data=data,
            json=json,
            params=params,
            files=files,
            headers=headers,  # type: ignore[arg-type]
        )
        handle_response(resp)
        return resp
