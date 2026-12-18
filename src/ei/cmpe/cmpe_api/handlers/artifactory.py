"""
Module of definition of ArtifactoryHandler

ArtifactoryHandler is used to management processes with an Artifactory instance :
- Fetching archives
- Pushing archives
- ...
"""

import re
from os import PathLike
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import BinaryIO

from loguru import logger

from ei.cmpe.cmpe_api.lib import ArtifactoryConnector
from ei.cmpe.cmpe_api.orm.types import RegionStageEnum
from ei.cmpe.cmpe_api.static import REPO_PIPELINE


class ArtifactoryHandler:
    """
    Handler of artifactory api
    """

    def __init__(self, artifactory_connector: ArtifactoryConnector):
        self.artifactory_connector = artifactory_connector

    def get_archive(
        self,
        artifactory_url: str,
        stage: str,
        package_name: str,
        package_version: str,
        pipeline: str | None = REPO_PIPELINE,
    ) -> BinaryIO:
        """
        Fetch an archive from the url provided
        :param url: url from which fetch the artifactory related archive
        :raises: requests.exceptions.HTTPError
        :return: a HTTP response
        """
        # extract the pth repository parh from artifactory_url assuming that the pipeline is always internal-terraform
        path = re.search(r"/internal-terraform-(prd|dev|sit|uat)/(.+)", artifactory_url).group(2)  # type: ignore[union-attr]
        # JHS Trace logger.debug(f"path : '{path}'")
        # JHS Trace logger.info(f"Fetch artifactory archive : '{artifactory_url}'")
        return self.artifactory_connector.get_archive(
            path=path,
            stage=stage,
            package_name=package_name,
            package_version=package_version,
            pipeline=pipeline,
        )

    def post_archive(
        self, archive_path: str | Path, stage: RegionStageEnum, package_name: str, package_version: str
    ) -> str:
        """
        Upload an archive to artifactory
        :param archive_path: path to archive file to upload
        :param stage: stage of the artifact archive.
        :param package_name: package name of the arifact in repo.
        :param package_version: version of the artifact in repo.
        :return: the path of storage of the artifact
        """
        logger.info(
            f"Pushing archive to artifactory : '{archive_path}' ➡ internal-terraform-{stage.get_stage().value.lower()}/project/{package_name}"
        )
        return self.artifactory_connector.upload_archive(archive_path, stage, package_name, package_version)

    @classmethod
    def save_archive(
        cls, archive_fileobj: BinaryIO, archive_prefix: str, archive_suffix: str | None = ".tar.gz"
    ) -> PathLike:
        """
        Save a file-like object archive as a temporary file
        :param archive_fileobj:
        :param archive_prefix: name of the archive (will be used as the prefix of the file saved)
        :param archive_suffix: suffix of the archive saved, .tar.gz by default
        """
        with NamedTemporaryFile(prefix=archive_prefix, suffix=archive_suffix, delete=False) as ntf:
            ntf.write(archive_fileobj.read())

        logger.info(f"Saving archive to disk : '{ntf.name}'")
        return Path(ntf.name)
