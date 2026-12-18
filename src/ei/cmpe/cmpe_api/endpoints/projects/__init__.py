"""
Module for /projects endpoints
"""

from fastapi import APIRouter

from . import artifact_archives, artifacts, plans, projects, runs

router = APIRouter(prefix="/projects")


router.include_router(projects.router)
router.include_router(plans.router)
router.include_router(artifacts.router)
router.include_router(artifact_archives.router)
router.include_router(runs.router)
