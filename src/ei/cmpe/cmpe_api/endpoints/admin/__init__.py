"""
Module for the definition of the router of the endpoints `/admin`
"""

from fastapi import APIRouter

from . import allowed_teams, projects, robin, services, settings, teams, terraform

router = APIRouter(prefix="/admin")


router.include_router(allowed_teams.router)
router.include_router(projects.router)
router.include_router(robin.router)
router.include_router(services.router)
router.include_router(settings.router)
router.include_router(teams.router)
router.include_router(terraform.router)

__all__ = ["router"]
