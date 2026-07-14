"""Video Pydantic schemas."""
from __future__ import annotations
from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List


class VideoStatsRead(BaseModel):
    views: int
    likes: int
    comments_count: int
    shares: int
    bookmarks: int
    engagement_rate: float
    fetched_at: datetime


class VideoAudienceRead(BaseModel):
    region: str
    gender: str
    age_group: str
    percentage: float


class VideoRetentionPoint(BaseModel):
    second: int
    percentage: float


class VideoRead(BaseModel):
    id: str
    channel_id: str
    platform: str
    description: Optional[str]
    cover_url: Optional[str]
    hashtags: List[str]
    published_at: Optional[datetime]
    stats: Optional[VideoStatsRead]
    audiences: List[VideoAudienceRead] = []
    retention: List[VideoRetentionPoint] = []
