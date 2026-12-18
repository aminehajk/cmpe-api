"""
Module of definition of /tools endpoints
"""

from fastapi import APIRouter

from ei.cmpe.cmpe_api.orm.types import ToolEnum

router = APIRouter(prefix="/tools")


@router.get("/", response_model=list[ToolEnum])
def fetch_tools():
    """
    Fetch tools from the database
    """
    return list(ToolEnum)
