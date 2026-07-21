"""User & Auth Pydantic schemas."""
from __future__ import annotations
from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional


class UserRead(BaseModel):
    id: str
    email: Optional[EmailStr]
    full_name: Optional[str]
    avatar_url: Optional[str]
    is_active: bool
    created_at: datetime


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class RefreshRequest(BaseModel):
    refresh_token: Optional[str] = None


class LoginRequest(BaseModel):
    email: EmailStr
    password: str
