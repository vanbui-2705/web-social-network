"""Refresh expiring Threads long-lived access tokens."""
from datetime import datetime, timedelta, timezone

from src.config.credentials import decrypt_credential, encrypt_credential
from src.config.database import get_db
from src.config.settings import settings
from src.services.threads.client import ThreadsApiClient


async def refresh_expiring_threads_accounts(client=None):
    db = get_db(); cutoff = datetime.now(timezone.utc)+timedelta(minutes=settings.provider_token_refresh_lead_minutes)
    accounts = await db.account.find_many(where={"platform": "threads", "isActive": True, "tokenExpiresAt": {"lte": cutoff}})
    api = client or ThreadsApiClient(); refreshed = failed = 0
    for account in accounts:
        try:
            payload = await api.refresh_long_lived_token(decrypt_credential(account.accessToken)); expires = int(payload.get("expires_in") or 0)
            await db.account.update(where={"id": account.id}, data={"accessToken": encrypt_credential(payload["access_token"]),
                "tokenExpiresAt": datetime.now(timezone.utc)+timedelta(seconds=expires) if expires else None})
            refreshed += 1
        except Exception: failed += 1
    return {"refreshed": refreshed, "failed": failed}
