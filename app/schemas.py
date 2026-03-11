# Pydantic request/response models

from pydantic import BaseModel, HttpUrl
from typing import Optional
from datetime import datetime

class URLCreate(BaseModel):
    owner: str
    original_url: HttpUrl
    custom_alias: Optional[str] = None
    expiry_duration: Optional[str] = "never"

class URLInfo(BaseModel):
    id: int
    owner: str
    original_url: HttpUrl
    short_code: str
    short_url: Optional[str] = None
    clicks: int
    created_at: datetime
    expires_at: Optional[datetime] = None

    class Config:
        orm_mode = True