"""Channel request schemas."""
from typing import Literal

from pydantic import BaseModel, Field


class ChannelUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=120)
    status: Literal["active", "paused"] | None = None
    timezone: str | None = Field(default=None, min_length=1, max_length=64)


class SyncRequest(BaseModel):
    resource: Literal["profile", "videos", "posts", "comments", "followers", "all"] = "all"
