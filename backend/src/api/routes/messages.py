"""Message / Inbox routes"""
from fastapi import APIRouter

router = APIRouter(prefix="/messages", tags=["messages"])
