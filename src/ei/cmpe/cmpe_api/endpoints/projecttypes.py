"""
Module of definition of /projecttypes endpoints
"""

from fastapi import APIRouter

from ei.cmpe.cmpe_api.orm.types import ProjectTypeEnum

router = APIRouter(prefix="/projecttypes")


@router.get("/", response_model=list[ProjectTypeEnum])
def fetch_projecttypes():
    """
    Fetch Project Types from Database/Enum
    """
    return list(ProjectTypeEnum)
