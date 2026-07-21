"""Application authentication and TikTok Login Kit OAuth."""
from __future__ import annotations

import secrets
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response
from fastapi.responses import RedirectResponse

from src.config.database import get_db
from src.config.credentials import encrypt_credential
from src.config.redis_client import get_redis
from src.config.security import create_access_token, decode_token, verify_password
from src.config.settings import settings
from src.middleware.auth import get_current_user
from src.schemas.user import LoginRequest, RefreshRequest, TokenResponse
from src.services.session_service import (
    clear_refresh_cookie,
    create_refresh_session,
    revoke_refresh_session,
    revoke_all_refresh_sessions,
    rotate_refresh_session,
    set_refresh_cookie,
)
from src.services.tiktok import TikTokApiError, TikTokDisplayClient
from src.services.threads import ThreadsApiClient, ThreadsApiError

router = APIRouter()

TIKTOK_DISPLAY_SCOPES = (
    "user.info.basic",
    "user.info.profile",
    "user.info.stats",
    "video.list",
)
OAUTH_STATE_PREFIX = "oauth:tiktok:state:"
THREADS_STATE_PREFIX = "oauth:threads:state:"


def _oauth_user(request: Request) -> str | None:
    value = request.headers.get("authorization", "")
    if not value.lower().startswith("bearer "):
        return None
    payload = decode_token(value.split(" ", 1)[1])
    return payload.get("sub") if payload and payload.get("type") == "access" else None


@router.get("/tiktok/login")
async def tiktok_login(request: Request) -> dict[str, str | int]:
    """Create a one-time OAuth state and return the TikTok consent URL."""
    if not settings.tiktok_client_key or not settings.tiktok_client_secret:
        raise HTTPException(503, "TikTok OAuth is not configured")

    state = secrets.token_urlsafe(32)
    try:
        await get_redis().setex(
            f"{OAUTH_STATE_PREFIX}{state}",
            settings.tiktok_oauth_state_ttl_seconds,
            _oauth_user(request) or "pending",
        )
    except RuntimeError as exc:
        raise HTTPException(503, "OAuth state store is unavailable") from exc

    authorize_url = TikTokDisplayClient().authorization_url(
        state=state, scopes=TIKTOK_DISPLAY_SCOPES
    )
    return {
        "authorize_url": authorize_url,
        "expires_in": settings.tiktok_oauth_state_ttl_seconds,
    }


@router.get("/threads/login")
async def threads_login(request: Request):
    if not settings.threads_app_id or not settings.threads_app_secret:
        raise HTTPException(503, "Threads OAuth is not configured")
    state = secrets.token_urlsafe(32)
    await get_redis().setex(f"{THREADS_STATE_PREFIX}{state}", settings.tiktok_oauth_state_ttl_seconds, _oauth_user(request) or "pending")
    return {"authorize_url": ThreadsApiClient().authorization_url(state), "expires_in": settings.tiktok_oauth_state_ttl_seconds}


@router.get("/threads/callback")
async def threads_callback(request: Request, code: str = Query(min_length=1), state: str = Query(min_length=16)):
    stored_state = await get_redis().getdel(f"{THREADS_STATE_PREFIX}{state}")
    if not stored_state:
        raise HTTPException(400, "OAuth state is invalid or expired")
    linking_user_id = stored_state if stored_state != "pending" else None
    client = ThreadsApiClient()
    try:
        token_data = await client.exchange_code(code)
        token_data = await client.exchange_long_lived_token(token_data["access_token"])
        access_token = token_data["access_token"]
        profile = await client.get_profile(access_token)
    except (KeyError, ThreadsApiError) as exc:
        raise HTTPException(502, str(exc)) from exc
    platform_uid = str(token_data.get("user_id") or profile.get("id") or "")
    if not platform_uid:
        raise HTTPException(502, "Threads did not return user id")
    db = get_db()
    account = await db.account.find_first(where={"platform": "threads", "platformUid": platform_uid})
    expires_in = int(token_data.get("expires_in") or 0)
    account_data = {
        "username": profile.get("username") or platform_uid, "displayName": profile.get("name"),
        "avatarUrl": profile.get("threads_profile_picture_url"), "accessToken": encrypt_credential(access_token),
        "scopes": "threads_basic,threads_manage_insights,threads_read_replies,threads_manage_replies",
        "integrationType": "official", "isActive": True,
        "tokenExpiresAt": datetime.now(timezone.utc) + timedelta(seconds=expires_in) if expires_in else None,
    }
    if account:
        if linking_user_id and account.userId != linking_user_id: raise HTTPException(409, "Threads account is linked to another user")
        account = await db.account.update(where={"id": account.id}, data=account_data); user_id = account.userId
    else:
        if linking_user_id:
            user_id = linking_user_id
        else:
            user = await db.user.create(data={"fullName": profile.get("name") or profile.get("username")}); user_id = user.id
        account = await db.account.create(data={**account_data, "userId": user_id, "platform": "threads", "platformUid": platform_uid})
        await db.channel.create(data={"userId": user_id, "accountId": account.id, "name": profile.get("name") or profile.get("username") or "Threads", "platform": "threads", "handle": profile.get("username") or platform_uid})
    if not await db.staff.find_first(where={"userId": user_id}):
        await db.staff.create(data={"userId": user_id, "role": "admin", "assignedAccounts": "[]"})
    refresh = await create_refresh_session(user_id, request.headers.get("user-agent"), request.client.host if request.client else None)
    redirect = RedirectResponse(f"{settings.next_public_app_url.rstrip('/')}/channels?connected=threads", status_code=302)
    set_refresh_cookie(redirect, refresh)
    return redirect


@router.get("/tiktok/callback")
async def tiktok_callback(
    request: Request,
    code: str = Query(min_length=1), state: str = Query(min_length=16)
):
    """Verify state, exchange the code and persist the linked TikTok account."""
    redis = get_redis()
    state_key = f"{OAUTH_STATE_PREFIX}{state}"
    stored_state = await redis.getdel(state_key)
    if not stored_state:
        raise HTTPException(400, "OAuth state is invalid or expired")
    linking_user_id = stored_state if stored_state != "pending" else None

    client = TikTokDisplayClient()
    try:
        token_data = await client.exchange_code(code)
        access_token = token_data["access_token"]
        profile = await client.get_user_info(access_token)
    except (KeyError, TikTokApiError) as exc:
        detail = str(exc) if isinstance(exc, TikTokApiError) else "Malformed TikTok token response"
        raise HTTPException(502, detail) from exc

    open_id = token_data.get("open_id") or profile.get("open_id")
    if not open_id:
        raise HTTPException(502, "TikTok did not return open_id")

    db = get_db()
    account = await db.account.find_first(
        where={"platform": "tiktok", "platformUid": open_id}
    )
    expires_in = int(token_data.get("expires_in") or 0)
    expires_at = (
        datetime.now(timezone.utc) + timedelta(seconds=expires_in)
        if expires_in
        else None
    )
    account_data = {
        "username": profile.get("display_name") or open_id,
        "displayName": profile.get("display_name"),
        "avatarUrl": profile.get("avatar_url"),
        "accessToken": encrypt_credential(access_token),
        "refreshToken": encrypt_credential(token_data.get("refresh_token")),
        "tokenExpiresAt": expires_at,
        "scopes": token_data.get("scope", ""),
        "integrationType": "display",
        "isActive": True,
    }

    if account:
        if linking_user_id and account.userId != linking_user_id:
            raise HTTPException(409, "TikTok account is linked to another user")
        account = await db.account.update(where={"id": account.id}, data=account_data)
        user_id = account.userId
    else:
        if linking_user_id:
            user_id = linking_user_id
        else:
            user = await db.user.create(data={"email": None, "fullName": profile.get("display_name")})
            user_id = user.id
        account = await db.account.create(
            data={
                **account_data,
                "userId": user_id,
                "platform": "tiktok",
                "platformUid": open_id,
            }
        )
        await db.channel.create(
            data={
                "userId": user_id,
                "accountId": account.id,
                "name": profile.get("display_name") or "TikTok",
                "platform": "tiktok",
                "handle": profile.get("display_name") or open_id,
                "followerCount": profile.get("follower_count"),
                "verified": bool(profile.get("is_verified", False)),
            }
        )
    if not await db.staff.find_first(where={"userId": user_id}):
        await db.staff.create(data={"userId": user_id, "role": "admin", "assignedAccounts": "[]"})

    refresh = await create_refresh_session(user_id, request.headers.get("user-agent"), request.client.host if request.client else None)
    redirect = RedirectResponse(f"{settings.next_public_app_url.rstrip('/')}/channels?connected=tiktok", status_code=302)
    set_refresh_cookie(redirect, refresh)
    return redirect


@router.post("/refresh")
async def refresh_token(request: Request, response: Response, body: RefreshRequest | None = None) -> TokenResponse:
    token = (body.refresh_token if body else None) or request.cookies.get(settings.refresh_cookie_name)
    if not token:
        raise HTTPException(401, "Invalid refresh token")
    rotated = await rotate_refresh_session(token, request.headers.get("user-agent"), request.client.host if request.client else None)
    if not rotated:
        clear_refresh_cookie(response)
        raise HTTPException(401, "Invalid refresh token")
    user_id, new_token = rotated
    db = get_db()
    staff = await db.staff.find_first(where={"userId": user_id})
    account = await db.account.find_first(where={"userId": user_id, "isActive": True})
    role = staff.role.value if staff and hasattr(staff.role, "value") else (str(staff.role) if staff else "viewer")
    set_refresh_cookie(response, new_token)
    return TokenResponse(access_token=create_access_token({"sub": user_id, "role": role, "account_id": account.id if account else None}))


@router.post("/login", response_model=TokenResponse)
async def login(body: LoginRequest, request: Request, response: Response) -> TokenResponse:
    db = get_db()
    user = await db.user.find_unique(where={"email": str(body.email)})
    if not user or not user.isActive or not user.passwordHash or not verify_password(body.password, user.passwordHash):
        raise HTTPException(401, "Invalid email or password")
    staff = await db.staff.find_first(where={"userId": user.id})
    role = staff.role.value if staff and hasattr(staff.role, "value") else (str(staff.role) if staff else "viewer")
    account = await db.account.find_first(where={"userId": user.id, "isActive": True})
    refresh = await create_refresh_session(user.id, request.headers.get("user-agent"), request.client.host if request.client else None)
    set_refresh_cookie(response, refresh)
    return TokenResponse(access_token=create_access_token({"sub": user.id, "role": role, "account_id": account.id if account else None}))


@router.get("/me")
async def me(user=Depends(get_current_user)):
    db_user = await get_db().user.find_unique(where={"id": user["sub"]})
    if not db_user or not db_user.isActive:
        raise HTTPException(401, "User is inactive")
    active_channel = await get_redis().get(f"active_channel:{db_user.id}")
    return {"id": db_user.id, "email": db_user.email, "full_name": db_user.fullName, "role": user.get("role"), "active_channel_id": active_channel}


@router.post("/logout", status_code=204)
async def logout(request: Request, response: Response):
    token = request.cookies.get(settings.refresh_cookie_name)
    if token:
        await revoke_refresh_session(token)
    clear_refresh_cookie(response)


@router.post("/logout-all", status_code=204)
async def logout_all(response: Response, user=Depends(get_current_user)):
    await revoke_all_refresh_sessions(user["sub"])
    clear_refresh_cookie(response)
