"""Asynchronous report jobs with authenticated local download."""
import json
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from src.config.database import get_db
from src.middleware.rbac import require_permission
from src.services.access_control import can_access_account
from src.workers.tasks import enqueue_report

router = APIRouter()


class ReportBody(BaseModel):
    account_id: str
    type: str
    format: str = "csv"
    filters: dict = Field(default_factory=dict)


def _item(row):
    return {"id": row.id, "account_id": row.accountId, "type": row.type, "format": str(getattr(row.format, "value", row.format)),
            "status": str(getattr(row.status, "value", row.status)), "rows_count": row.rowsCount, "error": row.errorMsg,
            "created_at": row.createdAt, "completed_at": row.completedAt}


async def _owned(job_id: str, user_id: str):
    row = await get_db().reportjob.find_first(where={"id": job_id, "userId": user_id})
    if not row: raise HTTPException(404, "Report not found")
    return row


@router.post("", status_code=202)
async def create_report(body: ReportBody, user=Depends(require_permission("reports.write"))):
    if body.type not in {"video", "thread", "follower"}: raise HTTPException(422, "Unsupported report type")
    if body.format not in {"csv", "xlsx", "pdf"}: raise HTTPException(422, "Unsupported report format")
    db = get_db(); account = await db.account.find_first(where={"id": body.account_id, "isActive": True}) if await can_access_account(user["sub"], body.account_id) else None
    if not account: raise HTTPException(404, "Account not found")
    job = await db.reportjob.create(data={"userId": user["sub"], "accountId": account.id, "type": body.type,
        "filters": json.dumps(body.filters), "format": body.format})
    enqueue_report(job.id)
    return _item(job)


@router.get("")
async def list_reports(page: int = Query(1, ge=1), page_size: int = Query(30, ge=1, le=100), user=Depends(require_permission("reports.read"))):
    db = get_db(); where = {"userId": user["sub"]}; rows = await db.reportjob.find_many(where=where, order={"createdAt": "desc"}, skip=(page-1)*page_size, take=page_size)
    return {"items": [_item(x) for x in rows], "page": page, "page_size": page_size, "total": await db.reportjob.count(where=where)}


@router.get("/{job_id}")
async def report_status(job_id: str, user=Depends(require_permission("reports.read"))): return _item(await _owned(job_id, user["sub"]))


@router.get("/{job_id}/download")
async def download_report(job_id: str, user=Depends(require_permission("reports.read"))):
    job = await _owned(job_id, user["sub"])
    if str(getattr(job.status, "value", job.status)) != "done" or not job.filePath: raise HTTPException(409, "Report is not ready")
    file = await get_db().reportfile.find_unique(where={"jobId": job.id}); path = Path(job.filePath).resolve()
    if not path.is_file(): raise HTTPException(410, "Report file expired")
    return FileResponse(path, filename=file.fileName if file else path.name, media_type=file.mimeType if file else None)


@router.delete("/{job_id}", status_code=204)
async def delete_report(job_id: str, user=Depends(require_permission("reports.write"))):
    job = await _owned(job_id, user["sub"])
    if job.filePath: Path(job.filePath).unlink(missing_ok=True)
    await get_db().reportjob.delete(where={"id": job.id})
