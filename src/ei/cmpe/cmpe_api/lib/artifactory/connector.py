"""
Module of definition of Artifactory Connector
"""

from io import BytesIO
from pathlib import Path
from typing import BinaryIO

from loguru import logger
from requests import HTTPError

from ei.cmpe.cmpe_api.config import get_artifactory_settings
from ei.cmpe.cmpe_api.lib.connector import Connector
from ei.cmpe.cmpe_api.orm.types import RegionStageEnum
from ei.cmpe.cmpe_api.static import (
    ARTIFACT_ARTIFACTORY_URL,
    ARTIFACT_REPO_REPOSITORY,
    REPO_PIPELINE,
    REPO_URI_TRANSFER_ARTIFACT,
)


class ArtifactoryConnector(Connector):
    """
    Connector to handle communication with an Artifactory instance :
    - Download archive
    - Upload archive
    Plus additional :
    - Ping repository
    """

    def __init__(self):
        artifactory_settings = get_artifactory_settings()

        super().__init__(url=artifactory_settings.url)

        self.app_id = artifactory_settings.app_id
        self.app_key = artifactory_settings.app_key
        self.api_token = artifactory_settings.api_token

    @property
    def headers(self) -> dict:
        return {
            "app_id": self.app_id,
            "app_key": self.app_key,
            "Authorization": "Basic " + self.api_token,
        }

    def get_archive(
        self, path: str, stage: str, package_name: str, package_version: str, pipeline: str | None = REPO_PIPELINE
    ) -> BinaryIO:
        """
        Fetch an archive from the artifactory repository
        :param repo_url: path to the repo on artifactory
        :raises: requests.exceptions.HTTPError
        """
        url = REPO_URI_TRANSFER_ARTIFACT.format(
            pipeline=pipeline, stage=stage, package_name=package_name, package_version=package_version
        )
        params = {"path": path}
        logger.debug(f"path : '{path}'")
        logger.debug(f"url : '{url}'")
        req = self.get(url, params=params, headers=self.headers, stream=True)
        return BytesIO(req.content)  # type: ignore[union-attr]

    def ping(self) -> bool:
        """
        Ping a resource of Artifactory in order to assert the availability
        :return: True if Artifactory is available, False otherwise
        """
        url = "internal-terraform-dev-local/"
        status = True
        try:
            _ = self.get(url, headers=self.headers)
        except HTTPError as httpe:
            logger.warning(httpe)
            status = False
        return status

    def upload_archive(
        self, archive_path: str | Path, region_stage: RegionStageEnum, package_name: str, package_version: str
    ) -> str:
        """
        :param archive_path: path to file / archive to send
        :param stage: stage of the artifact archive.
        :param package_name: package name of the arifact in repo.
        :param package_version: version of the artifact in repo.
        :raises: requests.exceptions.HTTPError
        :return: the url of storage of the archive
        """
        stage = region_stage.get_stage().value.lower()
        url = REPO_URI_TRANSFER_ARTIFACT.format(
            pipeline=REPO_PIPELINE, stage=stage, package_name=package_name, package_version=package_version
        )
        path = ARTIFACT_REPO_REPOSITORY.format(package_name=package_name, package_version=package_version + ".tar.gz")
        headers = self.headers.copy()
        headers["Content-Type"] = "application/gzip"
        params = {"path": path}
        # Files data creation
        with open(archive_path, "rb") as file:
            response = self.put(url, params=params, data=file, headers=headers)
            response.raise_for_status()  # type: ignore[union-attr]
        artifactory_url = ARTIFACT_ARTIFACTORY_URL.format(stage=stage, path=path)
        return artifactory_url
