"""
Module for /admin/terraform/ endpoints
"""

from fastapi import APIRouter

from . import configuration_versions, organizations, projects, runs, workspaces

router = APIRouter(prefix="/terraform/{stage}")


router.include_router(configuration_versions.router)
router.include_router(organizations.router)
router.include_router(projects.router)
router.include_router(runs.router)
router.include_router(workspaces.router)
