"""
Module for /admin/terraform/workspaces endpoints
"""

from fastapi import APIRouter

from . import configuration_versions, runs, variables, workspaces

router = APIRouter(prefix="/workspaces")


router.include_router(configuration_versions.router)
router.include_router(runs.router)
router.include_router(variables.router)
router.include_router(workspaces.router)
