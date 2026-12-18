from fastapi import APIRouter, Depends, status

from ei.cmpe.cmpe_api.dependencies.security import user_authorization
from ei.cmpe.cmpe_api.schemas import User

router = APIRouter(prefix="/authenticate")


@router.get("/", response_model=User, status_code=status.HTTP_200_OK)
def authenticate(user: User = Depends(user_authorization)):
    """
    Get the user
    """
    return user
