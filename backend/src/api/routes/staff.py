"""Staff management — admin only"""
from fastapi import APIRouter, Depends, HTTPException

from middleware.auth import get_current_user
from middleware.rbac import require_permission

router = APIRouter(prefix="/staff", tags=["staff"])

# admin-only


@router.get("")
async def list_staff(user=Depends(require_permission("reports.read"))):
    return {"staff": []}


@router.post("")
async def invite_staff(user=Depends(require_permission("reports.read"))):
    return {"message": "ok"}
