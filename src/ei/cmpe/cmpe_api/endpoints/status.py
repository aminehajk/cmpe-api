"""
Endpoints for api health check
"""

import traceback
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Request, status
from loguru import logger
from pydantic import BaseModel
from sqlalchemy import text
from sqlalchemy.orm import Session

from ei.cmpe.cmpe_api.config.settings import TerraformSettings
from ei.cmpe.cmpe_api.dependencies import (
    get_artifactory_connector,
    get_astro_connector,
    get_db,
    get_terraform_handler,
    get_tf_settings,
    get_vault,
)
from ei.cmpe.cmpe_api.handlers import TerraformHandler
from ei.cmpe.cmpe_api.lib import ArtifactoryConnector, AstroConnector, Vault
from ei.cmpe.cmpe_api.orm.types import RegionStageEnum

router = APIRouter(prefix="/status")


class StatusResponse(BaseModel):
    status: Literal["OK", "KO"]
    version: str | None = None


@router.get("/", response_model=StatusResponse, status_code=status.HTTP_200_OK)
def get_status(request: Request):
    """
    Ping and check the availability of the API.
    No further health check is done, for more please use the other endpoints.
    """
    return {"status": "OK", "version": request.app.version}


@router.get(
    "/artifactory", response_model=StatusResponse, response_model_exclude_none=True, status_code=status.HTTP_200_OK
)
def get_artifactory_status(artifactory_connector: ArtifactoryConnector = Depends(get_artifactory_connector)):
    """
    Check the availability of Artifactory apis
    """
    artifactory_status = artifactory_connector.ping()
    return {"status": "OK" if artifactory_status else "KO"}


@router.get("/astro", response_model=StatusResponse, response_model_exclude_none=True, status_code=status.HTTP_200_OK)
def get_astro_status(astro_connector: AstroConnector = Depends(get_astro_connector)):
    """
    Check the availability of Astro apis
    """
    _ = astro_connector.get_structure_from_origin_code("3P30", "INFO")
    return {"status": "OK"}


@router.get(
    "/database", response_model=StatusResponse, response_model_exclude_none=True, status_code=status.HTTP_200_OK
)
def get_database_status(db: Session = Depends(get_db)):
    """
    Test the health and check the availability of the database
    """
    stmt = text("SELECT 1")
    _ = db.execute(stmt)
    return {"status": "OK"}


@router.get("/health_check", status_code=status.HTTP_200_OK)
def get_health_check(
    artifactory_connector: ArtifactoryConnector = Depends(get_artifactory_connector),
    astro_connector: AstroConnector = Depends(get_astro_connector),
    db: Session = Depends(get_db),
    vault: Vault = Depends(get_vault),
):
    """
    Test health and check availability of every dependencies of the application :\n
    - Artifactory\n
    - Astro\n
    - Database\n
    - Terraform\n
    - Vault
    r"""
    # Artifactory Check
    artifactory_status = True
    try:
        get_artifactory_status(artifactory_connector)
    except Exception as e:  # noqa: BLE001
        logger.warning(str(e))
        artifactory_status = False

    # Astro Check
    astro_status = True
    try:
        get_astro_status(astro_connector)
    except Exception as e:  # noqa: BLE001
        logger.warning(str(e))
        astro_status = False

    # Database Check
    db_status = True
    try:
        get_database_status(db)
    except Exception as e:  # noqa: BLE001
        logger.warning(str(e))
        db_status = False

    # Vault Check
    vault_status = True
    try:
        get_vault_status(vault)
    except Exception as e:  # noqa: BLE001
        logger.warning(str(e))
        vault_status = False

    return {
        "artifactory": "OK" if artifactory_status else "KO",
        "astro": "OK" if astro_status else "KO",
        "database": "OK" if db_status else "KO",
        "vault": "OK" if vault_status else "KO",
    }


@router.get(
    "/terraform",
    response_model=dict[str, StatusResponse],
    response_model_exclude_none=True,
    status_code=status.HTTP_200_OK,
)
def get_terraform_status(tf_settings: TerraformSettings = Depends(get_tf_settings)):
    """
    Check the availability of all Terraform apis
    """
    terraform_status = {}

    for key, val in iter(tf_settings):
        tf_stage_status = TerraformHandler(url=val.URL).get_status()
        terraform_status[key] = {"status": "OK" if tf_stage_status else "KO"}

    return terraform_status


@router.get(
    "/terraform/{stage}",
    response_model=StatusResponse,
    response_model_exclude_none=True,
    status_code=status.HTTP_200_OK,
)
def get_terraform_status_stage(
    stage: RegionStageEnum, terraform_handler: TerraformHandler = Depends(get_terraform_handler)
):
    """
    Check the availability of Terraform apis on a specific stage
    """
    terraform_status = terraform_handler.get_status()
    return {"status": "OK" if terraform_status else "KO"}


@router.get("/vault", response_model=StatusResponse, response_model_exclude_none=True, status_code=status.HTTP_200_OK)
def get_vault_status(vault: Vault = Depends(get_vault)):
    """
    Check the availability of vault
    """
    try:
        vault.login()
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e)) from e
    else:
        return {"status": "OK"}
