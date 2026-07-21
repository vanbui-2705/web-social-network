"""Role-based access control middleware"""
from fastapi import HTTPException, Depends

from src.middleware.auth import get_current_user

ROLES = {
    "admin": ["*"],
    "manager": ["videos.read", "videos.write", "threads.read", "threads.write",
                "comments.read", "comments.write", "messages.read", "messages.write",
                "followers.read", "analytics.read", "reports.read", "reports.write",
                "accounts.read", "channels.read", "channels.write", "sync.write"],
    "editor": ["videos.read", "threads.read", "comments.read", "comments.write",
               "messages.read", "messages.write", "followers.read", "accounts.read",
               "channels.read"],
    "viewer": ["videos.read", "threads.read", "comments.read",
               "followers.read", "analytics.read", "reports.read", "accounts.read",
               "channels.read"],
}


def require_permission(permission: str):
    async def checker(user: dict = Depends(get_current_user)):
        role = user.get("role", "viewer")
        allowed = ROLES.get(role, [])
        if "*" not in allowed and permission not in allowed:
            raise HTTPException(status_code=403, detail="Forbidden")
        return user
    return checker
