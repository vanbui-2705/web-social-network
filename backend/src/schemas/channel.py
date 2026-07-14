"""Channel Pydantic schemas."""
from __future__ import annotations
from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List


class ChannelCreate(BaseModel):
    name: str
    platform: str
    handle: str


class ChannelRead(BaseModel):
    id: str
    name: str
    platform: str
    handle: str
    follower_count: Optional[int]
    verified: bool
