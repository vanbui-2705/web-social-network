"""Connected provider account management."""
from fastapi import APIRouter, Depends, HTTPException

from src.config.database import get_db
from src.middleware.rbac import require_permission
from src.services.access_control import accessible_account_ids

router = APIRouter()


def enum_value(value):
    return value.value if hasattr(value, "value") else str(value)


@router.get("")
async def list_accounts(user=Depends(require_permission("accounts.read"))):
    db = get_db(); account_ids = await accessible_account_ids(user["sub"])
    accounts = await db.account.find_many(where={"id": {"in": account_ids}, "isActive": True})
    return {"items": [{
        "id": item.id,
        "platform": enum_value(item.platform),
        "username": item.username,
        "display_name": item.displayName,
        "avatar_url": item.avatarUrl,
        "integration_type": item.integrationType,
        "scopes": [scope for scope in item.scopes.split(",") if scope],
        "token_expires_at": item.tokenExpiresAt,
        "last_synced_at": item.lastSyncedAt,
        "is_active": item.isActive,
    } for item in accounts], "total": len(accounts)}


@router.delete("/{account_id}", status_code=204)
async def disconnect_account(account_id: str, user=Depends(require_permission("accounts.write"))):
    db = get_db()
    account = await db.account.find_first(where={"id": account_id, "userId": user["sub"], "isActive": True})
    if not account:
        raise HTTPException(404, "Account not found")
    await db.account.update(where={"id": account.id}, data={"isActive": False})
    await db.channel.update_many(where={"accountId": account.id}, data={"status": "disconnected"})
