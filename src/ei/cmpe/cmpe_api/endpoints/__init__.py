"""
Module for the definition of application router
"""

from fastapi import APIRouter, Depends

from src.ei.cmpe.cmpe_api.dependencies import admin_authorization, user_authorization

from . import auth, projects, projecttypes, robin, services, stages, status, teams, tools
from .admin import router as admin_router

router = APIRouter()

router.include_router(admin_router, tags=["Admin"], dependencies=[Depends(admin_authorization)])

router.include_router(auth.router, tags=["Authentication"])

router.include_router(status.router, tags=["Status"])

router.include_router(projects.router, tags=["Projects"], dependencies=[Depends(user_authorization)])

router.include_router(services.router, tags=["Services"], dependencies=[Depends(user_authorization)])


router.include_router(stages.router, tags=["Referentials"], dependencies=[Depends(user_authorization)])
router.include_router(tools.router, tags=["Referentials"], dependencies=[Depends(user_authorization)])
router.include_router(robin.router, tags=["Referentials"], dependencies=[Depends(user_authorization)])
router.include_router(teams.router, tags=["Referentials"], dependencies=[Depends(user_authorization)])
router.include_router(projecttypes.router, tags=["Referentials"], dependencies=[Depends(user_authorization)])

__all__ = ["router"]
