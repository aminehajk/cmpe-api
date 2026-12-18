"""
Module for the definition of the router of the endpoint `/admin/projects/`
"""

from fastapi import APIRouter

from . import artifact_archives, artifacts, plans, projects, runs

router = APIRouter(prefix="/projects")

router.include_router(projects.router)
router.include_router(plans.router)
router.include_router(artifacts.router)
router.include_router(artifact_archives.router)
router.include_router(runs.router)
