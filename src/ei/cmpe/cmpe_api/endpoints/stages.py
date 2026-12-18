"""
Module of definition of /stages endpoints
"""

from fastapi import APIRouter

from ei.cmpe.cmpe_api.orm.types import RegionStageEnum

router = APIRouter(prefix="/stages")


@router.get("/", response_model=list[RegionStageEnum])
def fetch_stages():
    """
    Fetch available stages
    """
    return list(RegionStageEnum)
