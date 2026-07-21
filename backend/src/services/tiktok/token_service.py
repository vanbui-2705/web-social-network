"""Refresh expiring TikTok OAuth credentials before scheduled syncs."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

from src.config.credentials import decrypt_credential, encrypt_credential
from src.config.database import get_db
from src.config.settings import settings
from src.services.tiktok.display_client import TikTokDisplayClient


async def refresh_expiring_tiktok_accounts(client: TikTokDisplayClient | None = None) -> dict[str, int]:
    db = get_db()
    deadline = datetime.now(timezone.utc) + timedelta(minutes=settings.provider_token_refresh_lead_minutes)
    accounts = await db.account.find_many(where={
        "platform": "tiktok", "isActive": True,
        "tokenExpiresAt": {"lte": deadline}, "refreshToken": {"not": None},
    })
    reader = client or TikTokDisplayClient()
    refreshed = failed = 0
    for account in accounts:
        try:
            old_refresh = decrypt_credential(account.refreshToken)
            if not old_refresh:
                continue
            payload = await reader.refresh_token(old_refresh)
            expires_in = int(payload.get("expires_in") or 0)
            await db.account.update(where={"id": account.id}, data={
                "accessToken": encrypt_credential(payload["access_token"]),
                "refreshToken": encrypt_credential(payload.get("refresh_token") or old_refresh),
                "tokenExpiresAt": datetime.now(timezone.utc) + timedelta(seconds=expires_in) if expires_in else None,
                "scopes": payload.get("scope", account.scopes),
            })
            refreshed += 1
        except Exception:
            failed += 1
    return {"refreshed": refreshed, "failed": failed}
