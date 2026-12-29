from fastapi import APIRouter, HTTPException, status, Depends
from pydantic import BaseModel, Field, ConfigDict
from ping.dependencies import current_user
from ping.security import is_safe_url


router = APIRouter(prefix="/projects", tags=["projects"])

class AddUrlRequest(BaseModel):
    model_config = ConfigDict(
        extra="forbid"
    )
    name: str = Field(min_length=1, max_length=100)
    url: str = Field(min_length=1, max_digits=2000 )
    interval_seconds: int = Field(default=60, ge=30, le=3600)



@router.post("", status_code=status.HTTP_201_CREATED)
def add_url(data: AddUrlRequest, user = Depends(current_user)):

    return