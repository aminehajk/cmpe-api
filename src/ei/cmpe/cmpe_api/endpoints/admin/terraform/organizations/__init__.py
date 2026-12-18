"""
Module for /admin/terraform/organizations endpoints
"""

from fastapi import APIRouter

from . import organizations, projects, providers, workspaces

router = APIRouter(prefix="/organizations")


router.include_router(organizations.router)
router.include_router(projects.router)
router.include_router(providers.router)
router.include_router(workspaces.router)
