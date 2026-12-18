"""
ArtifactoryArchiveBuilder is a class for the handling of Artifactory archives
"""

import glob
import tarfile
import zipfile
from io import BytesIO
from os import PathLike
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import IO

from loguru import logger


class ArtifactoryArchiveBuilder:
    @classmethod
    def _create_tar_info(cls, file_name: str, content: str) -> tuple[BytesIO, tarfile.TarInfo]:
        """
        Create a TarInfo object associated with its future content
        :param file_name: file name of the TarInfo file
        :param content: encoded content for the TarInfo file
        :return: a tuple BytesIO (encoded data) and TarInfo
        """
        content_encoded = content.encode()
        content_bytes = BytesIO(content_encoded)

        tar_info = tarfile.TarInfo(name=file_name)  # Defining the name of the file that will be created
        tar_info.size = len(content_encoded)
        return content_bytes, tar_info

    @classmethod
    def build_archive(cls, archive_name: str, directory_path: PathLike | str) -> IO:
        """
        Create a new artifactory archive with specified value
        The tar archive (https://docs.python.org/3/library/tempfile.html) is stored
        in a temporary file (https://docs.python.org/3/library/tempfile.html)
        Use tempfile.gettempdir() to know the path
        :param archive_name: name of the archive (without extension)
        :param directory_path: path to the directory containing the files to add to the archives
        :return:
        """
        files = glob.glob(str(directory_path) + "/*")

        with NamedTemporaryFile(prefix=archive_name, suffix=".tar.gz", delete=False) as temp_file:
            with tarfile.open(fileobj=temp_file, mode="w:gz") as tar:
                for file in files:
                    file_path = Path(file)
                    tar.add(file, arcname=file_path.name, recursive=False)

            temp_file.flush()
            temp_file.seek(0)

        logger.info(f"Writing archive to disk : '{temp_file.name}'")
        return temp_file

    @classmethod
    def get_example_files_from_archive(cls, archive_path: PathLike) -> dict[str, str]:
        """
        Extract / read the content of examples files (main.tf, providers.tf, variables.tf) in the archive
        :param archive_path: path of the archive to discover
        :return: the content (text) of the file
        """
        filenames = ["main.tf", "provider.tf", "providers.tf", "variables.tf"]
        file_2_content = {}

        archive_path_str = str(archive_path)
        if archive_path_str.endswith(".tar.gz"):
            # Handle .tar.gz archives
            with tarfile.open(archive_path, "r:gz") as tar:
                for filename in filenames:
                    try:
                        f = tar.extractfile(f"./example/{filename}")
                        content = f.read().decode("utf-8")  # type: ignore[union-attr]
                        file_2_content[filename] = content
                    except KeyError:  # if the file is not found in the archive
                        pass

        elif archive_path_str.endswith(".zip"):
            # Handle .zip archives
            with zipfile.ZipFile(archive_path, "r") as zipf:
                for filename in filenames:
                    try:
                        # Check if the file exists in the zip
                        with zipf.open(f"example/{filename}") as f:
                            content = f.read().decode("utf-8")
                            file_2_content[filename] = content
                    except KeyError:  # if the file is not found in the archive
                        pass

        return file_2_content

    @classmethod
    def verify_archive(cls, archive_path: str | Path) -> None:
        """
        Verifies if a .tar.gz archive is valid by listing its contents.
        :param archive_path: The path to the archive to be verified.
        """
        try:
            with tarfile.open(archive_path, "r:gz") as tar:
                tar.list()  # Affiche les fichiers contenus dans l'archive
            logger.info(f"L'archive '{archive_path}' est valide.")
        except tarfile.TarError as e:
            logger.error(f"L'archive '{archive_path}' est corrompue ou invalide : {e}")
