"""Auth routes — OAuth 2.0 + token refresh + register/login"""
import httpx
from fastapi import APIRouter, HTTPException, Depends
from jose import jwt
from config.settings import settings
from config.security import create_access_token, create_refresh_token, decode_token
from middleware.rbac import require_permission

router = APIRouter(prefix="/auth", tags=["auth"])


@router.get("/tiktok/login")
async def tiktok_login():
    """Redirect user to TikTok OAuth consent page."""
    if not settings.tiktok_client_key:
        raise HTTPException(500, "TikTok OAuth not configured")
    url = (
        "https://www.tiktok.com/v2/oauth/authorize/"
        f"?client_key={settings.tiktok_client_key}"
        f"&response_type=code"
        f"&scope=user.info.basic,video.list"
        f"&redirect_uri={settings.tiktok_redirect_uri}"
    )
    return {"authorize_url": url}


@router.get("/tiktok/callback")
async def tiktok_callback(code: str):
    """TikTok OAuth callback — exchange code for token, create user + account."""
    async with httpx.AsyncClient() as client:
        resp = await client.post(
            "https://open.tiktokapis.com/v2/oauth/token/",
            data={
                "client_key": settings.tiktok_client_key,
                "client_secret": settings.tiktok_client_secret,
                "code": code,
                "grant_type": "authorization_code",
                "redirect_uri": settings.tiktok_redirect_uri,
            },
        )
    if resp.status_code != 200:
        raise HTTPException(400, "TikTok token exchange failed")
    token_data = resp.json()["data"]

    # Get user info
    async with httpx.AsyncClient() as client:
        uresp = await client.get(
            "https://open.tiktokapis.com/v2/user/info/",
            headers={"Authorization": f"Bearer {token_data['access_token']}"},
            params={"fields": "open_id,union_id,display_name,avatar_url"},
        )
    if uresp.status_code != 200:
        raise HTTPException(400, "Failed to fetch TikTok user")
    u = uresp.json()["data"]["user"]

    # Upsert User + Account (pseudo-code — replace with Prisma call)
    # user = await prisma.user.upsert(...)
    # account = await prisma.account.upsert(...)

    access = create_access_token({"sub": u["open_id"], "role": "admin"})
    refresh = create_refresh_token({"sub": u["open_id"]})
    return {"access_token": access, "refresh_token": refresh, "token_type": "bearer"}


@router.get("/threads/login")
async def threads_login():
    """Redirect user to Instagram/Threads OAuth consent page."""
    if not settings.instagram_app_id:
        raise HTTPException(500, "Threads OAuth not configured")
    url = (
        "https://www.facebook.com/v18.0/dialog/oauth"
        f"?client_id={settings.instagram_app_id}"
        f"&redirect_uri={settings.instagram_redirect_uri}"
        f"&scope=instagram_basic,pages_show_list"
        f"&response_type=code"
    )
    return {"authorize_url": url}


@router.get("/threads/callback")
async def threads_callback(code: str):
    """Threads OAuth callback."""
    async with httpx.AsyncClient() as client:
        resp = await client.post(
            "https://graph.facebook.com/v18.0/oauth/access_token",
            params={
                "client_id": settings.instagram_app_id,
                "client_secret": settings.instagram_app_secret,
                "redirect_uri": settings.instagram_redirect_uri,
                "code": code,
            },
        )
    if resp.status_code != 200:
        raise HTTPException(400, "Threads token exchange failed")
    token_data = resp.json()
    # ... upsert logic similar to TikTok ...

    access = create_access_token({"sub": "threads-user-id", "role": "admin"})
    refresh = create_refresh_token({"sub": "threads-user-id"})
    return {"access_token": access, "refresh_token": refresh, "token_type": "bearer"}


@router.post("/refresh")
async def refresh_token(refresh_token: str):
    """Issue a new access token using a valid refresh token."""
    payload = decode_token(refresh_token)
    if payload is None or payload.get("type") != "refresh":
        raise HTTPException(401, "Invalid refresh token")
    access = create_access_token({"sub": payload["sub"], "role": payload.get("role", "viewer")})
    return {"access_token": access, "token_type": "bearer"}
