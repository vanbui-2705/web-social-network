"""Resolve account scopes for owners and delegated staff."""
import json

from src.config.database import get_db


async def accessible_account_ids(user_id: str) -> list[str]:
    db = get_db(); staff = await db.staff.find_first(where={"userId": user_id})
    if staff and staff.createdBy:
        configured = json.loads(staff.assignedAccounts or "[]")
        if configured:
            return configured
        owner_accounts = await db.account.find_many(where={"userId": staff.createdBy, "isActive": True})
        return [account.id for account in owner_accounts]
    own_accounts = await db.account.find_many(where={"userId": user_id, "isActive": True})
    return [account.id for account in own_accounts]


async def can_access_account(user_id: str, account_id: str) -> bool:
    return account_id in await accessible_account_ids(user_id)
