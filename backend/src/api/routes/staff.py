"""Staff lifecycle, account scopes and audit history."""
import json
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, EmailStr, Field

from src.config.database import get_db
from src.config.security import hash_password
from src.middleware.rbac import require_permission
from src.services.session_service import revoke_all_refresh_sessions

router = APIRouter()


class InviteBody(BaseModel):
    email: EmailStr
    full_name: str = Field(min_length=1, max_length=100)
    role: str
    account_ids: list[str] = Field(default_factory=list)
    temporary_password: str = Field(min_length=8, max_length=128)


class StaffPatch(BaseModel):
    role: str | None = None
    account_ids: list[str] | None = None
    active: bool | None = None


def _role(value): return str(getattr(value, "value", value))


async def _record(actor_id: str, staff_id: str, action: str, detail: str | None = None):
    await get_db().staffactivitylog.create(data={"staffId": staff_id, "action": action, "detail": detail or f"actor={actor_id}"})


async def _owned_staff(staff_id: str, owner_id: str):
    row = await get_db().staff.find_first(where={"id": staff_id, "OR": [{"userId": owner_id}, {"createdBy": owner_id}]})
    if not row: raise HTTPException(404, "Staff not found")
    return row


@router.get("")
async def list_staff(page: int = Query(1, ge=1), page_size: int = Query(30, ge=1, le=100),
                     user=Depends(require_permission("staff.manage"))):
    db = get_db(); where = {"OR": [{"userId": user["sub"]}, {"createdBy": user["sub"]}]}
    rows = await db.staff.find_many(where=where, skip=(page-1)*page_size, take=page_size, order={"createdAt": "desc"})
    items = []
    for row in rows:
        member = await db.user.find_unique(where={"id": row.userId})
        items.append({"id": row.id, "user_id": row.userId, "email": member.email, "full_name": member.fullName,
                      "active": member.isActive, "role": _role(row.role), "account_ids": json.loads(row.assignedAccounts or "[]")})
    return {"items": items, "page": page, "page_size": page_size, "total": await db.staff.count(where=where)}


@router.post("/invitations", status_code=201)
async def invite_staff(body: InviteBody, user=Depends(require_permission("staff.manage"))):
    if body.role not in {"manager", "editor", "viewer"}: raise HTTPException(422, "Invalid staff role")
    db = get_db()
    if await db.user.find_unique(where={"email": str(body.email)}): raise HTTPException(409, "Email already exists")
    for account_id in body.account_ids:
        if not await db.account.find_first(where={"id": account_id, "userId": user["sub"]}): raise HTTPException(404, "Assigned account not found")
    member = await db.user.create(data={"email": str(body.email), "fullName": body.full_name, "passwordHash": hash_password(body.temporary_password)})
    staff = await db.staff.create(data={"userId": member.id, "role": body.role, "assignedAccounts": json.dumps(body.account_ids), "createdBy": user["sub"]})
    await _record(user["sub"], staff.id, "staff.invited", str(body.email))
    return {"id": staff.id, "user_id": member.id, "email": member.email, "role": body.role}


@router.patch("/{staff_id}")
async def update_staff(staff_id: str, body: StaffPatch, user=Depends(require_permission("staff.manage"))):
    db = get_db(); staff = await _owned_staff(staff_id, user["sub"])
    data = {}
    if body.role is not None:
        if body.role not in {"manager", "editor", "viewer"}: raise HTTPException(422, "Invalid staff role")
        if staff.userId == user["sub"]: raise HTTPException(409, "You cannot change your own owner role")
        data["role"] = body.role
    if body.account_ids is not None:
        for account_id in body.account_ids:
            if not await db.account.find_first(where={"id": account_id, "userId": user["sub"]}): raise HTTPException(404, "Assigned account not found")
        data["assignedAccounts"] = json.dumps(body.account_ids)
    if data: staff = await db.staff.update(where={"id": staff.id}, data=data)
    if body.active is not None:
        await db.user.update(where={"id": staff.userId}, data={"isActive": body.active})
        if not body.active: await revoke_all_refresh_sessions(staff.userId)
    await _record(user["sub"], staff.id, "staff.updated")
    return {"id": staff.id, "role": _role(staff.role), "account_ids": json.loads(staff.assignedAccounts or "[]"), "active": body.active}


@router.delete("/{staff_id}", status_code=204)
async def disable_staff(staff_id: str, user=Depends(require_permission("staff.manage"))):
    db = get_db(); staff = await _owned_staff(staff_id, user["sub"])
    if staff.userId == user["sub"]: raise HTTPException(409, "You cannot disable your own account")
    await db.user.update(where={"id": staff.userId}, data={"isActive": False}); await revoke_all_refresh_sessions(staff.userId)
    await _record(user["sub"], staff.id, "staff.disabled")


@router.get("/activity")
async def activity(staff_id: str | None = None, page: int = Query(1, ge=1), page_size: int = Query(50, ge=1, le=100),
                   user=Depends(require_permission("staff.manage"))):
    db = get_db()
    owned = await db.staff.find_many(where={"OR": [{"userId": user["sub"]}, {"createdBy": user["sub"]}]})
    owned_ids = [x.id for x in owned]
    if staff_id and staff_id not in owned_ids: raise HTTPException(404, "Staff not found")
    where = {"staffId": staff_id} if staff_id else {"staffId": {"in": owned_ids}}
    rows = await db.staffactivitylog.find_many(where=where, order={"createdAt": "desc"}, skip=(page-1)*page_size, take=page_size)
    return {"items": [{"id": x.id, "staff_id": x.staffId, "action": x.action, "detail": x.detail, "created_at": x.createdAt} for x in rows],
            "page": page, "page_size": page_size, "total": await db.staffactivitylog.count(where=where)}
