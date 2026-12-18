"""
Module for /admin/terraform/runs endpoints
"""

from fastapi import APIRouter, Depends, Response, status

from ei.cmpe.cmpe_api.dependencies import get_terraform_handler
from ei.cmpe.cmpe_api.handlers import TerraformHandler
from ei.cmpe.cmpe_api.lib.terraform.schemas import Run
from ei.cmpe.cmpe_api.orm.types import RegionStageEnum

router = APIRouter(prefix="/runs")


@router.post("/{run_id}/apply", status_code=status.HTTP_202_ACCEPTED)
def apply_run(
    stage: RegionStageEnum,
    run_id: str,
    comment: str | None = None,
    tfe_handler: TerraformHandler = Depends(get_terraform_handler),
):
    """
    Apply a Terraform run that is paused waiting for confirmation after a plan.
    The request to perform an apply is queued ; the apply might not happen immediately.

    [https://developer.hashicorp.com/terraform/enterprise/api-docs/run#apply-a-run](https://developer.hashicorp.com/terraform/enterprise/api-docs/run#apply-a-run)
    """
    tfe_handler.apply_run(run_id=run_id, comment=comment)
    return Response(status_code=status.HTTP_202_ACCEPTED)


@router.post("/{run_id}/cancel", status_code=status.HTTP_202_ACCEPTED)
def cancel_run(
    stage: RegionStageEnum, run_id: str, comment: str, tfe_handler: TerraformHandler = Depends(get_terraform_handler)
):
    """
    Cancel / Interrupt a run that is currently planning or applying.
    The request to perform a cancel is queued ; the cancel might not happen immediately.

    [https://developer.hashicorp.com/terraform/enterprise/api-docs/run#cancel-a-run](https://developer.hashicorp.com/terraform/enterprise/api-docs/run#cancel-a-run)
    """
    tfe_handler.cancel_run(run_id=run_id, comment=comment)
    return Response(status_code=status.HTTP_202_ACCEPTED)


@router.get("/{run_id}", response_model=Run)
def get_run(stage: RegionStageEnum, run_id: str, tfe_handler: TerraformHandler = Depends(get_terraform_handler)):
    """
    Get a Terraform run

    [https://developer.hashicorp.com/terraform/enterprise/api-docs/run#get-run-details](https://developer.hashicorp.com/terraform/enterprise/api-docs/run#get-run-details)
    """
    return tfe_handler.get_run(run_id)
