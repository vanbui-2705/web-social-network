"""Opaque, rotating refresh sessions stored as hashes."""
from __future__ import annotations

import hashlib
import secrets
from datetime import datetime, timedelta, timezone

from fastapi import Response

from src.config.database import get_db
from src.config.settings import settings


def token_hash(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


async def create_refresh_session(user_id: str, user_agent: str | None, ip: str | None) -> str:
    token = secrets.token_urlsafe(48)
    await get_db().refreshsession.create(data={
        "userId": user_id,
        "tokenHash": token_hash(token),
        "userAgent": user_agent,
        "ipAddress": ip,
        "expiresAt": datetime.now(timezone.utc) + timedelta(days=settings.refresh_token_expire_days),
    })
    return token


async def rotate_refresh_session(token: str, user_agent: str | None, ip: str | None):
    db = get_db()
    session = await db.refreshsession.find_unique(where={"tokenHash": token_hash(token)})
    now = datetime.now(timezone.utc)
    if not session or session.revokedAt or session.expiresAt <= now:
        return None
    new_token = await create_refresh_session(session.userId, user_agent, ip)
    replacement = await db.refreshsession.find_unique(where={"tokenHash": token_hash(new_token)})
    await db.refreshsession.update(
        where={"id": session.id},
        data={"revokedAt": now, "replacedById": replacement.id if replacement else None},
    )
    return session.userId, new_token


async def revoke_refresh_session(token: str) -> None:
    db = get_db()
    session = await db.refreshsession.find_unique(where={"tokenHash": token_hash(token)})
    if session and not session.revokedAt:
        await db.refreshsession.update(where={"id": session.id}, data={"revokedAt": datetime.now(timezone.utc)})


async def revoke_all_refresh_sessions(user_id: str) -> None:
    await get_db().refreshsession.update_many(
        where={"userId": user_id, "revokedAt": None},
        data={"revokedAt": datetime.now(timezone.utc)},
    )


def set_refresh_cookie(response: Response, token: str) -> None:
    response.set_cookie(
        settings.refresh_cookie_name,
        token,
        max_age=settings.refresh_token_expire_days * 86400,
        httponly=True,
        secure=settings.environment.lower() == "production",
        samesite="lax",
        path="/api/v1/auth",
    )


def clear_refresh_cookie(response: Response) -> None:
    response.delete_cookie(settings.refresh_cookie_name, path="/api/v1/auth")
