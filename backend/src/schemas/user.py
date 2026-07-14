"""User & Auth Pydantic schemas."""
from __future__ import annotations
from pydantic import BaseModel, EmailStr
from datetime import datetime


class UserRead(BaseModel):
    id: str
    email: str
    full_name: Optional[str]
    avatar_url: Optional[str]
    is_active: bool
    created_at: datetime


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class RefreshRequest(BaseModel):
    refresh_token: str
