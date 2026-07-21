"""Generate tenant-scoped report artifacts from normalized PostgreSQL data."""
import csv
import json
from datetime import datetime, timezone
from pathlib import Path

from src.config.database import get_db
from src.config.settings import settings


async def _rows(job):
    db = get_db()
    if job.type == "video":
        records = await db.video.find_many(where={"accountId": job.accountId}, order={"publishedAt": "desc"})
        return [["id", "platform_id", "description", "published_at"], *[[x.id, x.platformId, x.description or "", x.publishedAt.isoformat() if x.publishedAt else ""] for x in records]]
    if job.type == "thread":
        records = await db.threadpost.find_many(where={"accountId": job.accountId}, order={"createdAt": "desc"})
        return [["id", "platform_id", "text", "created_at"], *[[x.id, x.platformId, x.text or "", x.createdAt.isoformat()] for x in records]]
    if job.type == "follower":
        records = await db.followersnapshot.find_many(where={"accountId": job.accountId}, order={"snapshotAt": "desc"})
        return [["channel_id", "count", "delta", "snapshot_at"], *[[x.channelId, x.followerCount, x.followerDelta, x.snapshotAt.isoformat()] for x in records]]
    raise ValueError("Unsupported report type")


async def process_report_job(job_id: str):
    db = get_db(); job = await db.reportjob.find_unique(where={"id": job_id})
    if not job: raise ValueError("Report job not found")
    await db.reportjob.update(where={"id": job.id}, data={"status": "running", "errorMsg": None})
    try:
        rows = await _rows(job); extension = str(getattr(job.format, "value", job.format)); root = Path(settings.report_storage_path).resolve()
        root.mkdir(parents=True, exist_ok=True); path = root / f"{job.id}.{extension}"
        if extension == "csv":
            with path.open("w", newline="", encoding="utf-8-sig") as stream: csv.writer(stream).writerows(rows)
            mime = "text/csv"
        elif extension == "xlsx":
            try: from openpyxl import Workbook
            except ImportError as exc: raise RuntimeError("XLSX export requires the openpyxl package") from exc
            book = Workbook(); sheet = book.active
            for row in rows: sheet.append(row)
            book.save(path); mime = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        elif extension == "pdf":
            try:
                from reportlab.lib.pagesizes import A4
                from reportlab.pdfgen import canvas
            except ImportError as exc: raise RuntimeError("PDF export requires the reportlab package") from exc
            pdf = canvas.Canvas(str(path), pagesize=A4); y = 810
            for row in rows:
                pdf.drawString(30, y, " | ".join(str(value)[:80] for value in row)); y -= 18
                if y < 40: pdf.showPage(); y = 810
            pdf.save(); mime = "application/pdf"
        else: raise ValueError("Unsupported report format")
        completed = datetime.now(timezone.utc)
        await db.reportjob.update(where={"id": job.id}, data={"status": "done", "filePath": str(path), "rowsCount": max(0, len(rows)-1), "completedAt": completed})
        await db.reportfile.upsert(where={"jobId": job.id}, data={"create": {"jobId": job.id, "fileName": path.name, "fileSize": path.stat().st_size, "mimeType": mime},
            "update": {"fileName": path.name, "fileSize": path.stat().st_size, "mimeType": mime}})
        return {"rows": max(0, len(rows)-1), "path": str(path)}
    except Exception as exc:
        await db.reportjob.update(where={"id": job.id}, data={"status": "failed", "errorMsg": str(exc)[:1000], "completedAt": datetime.now(timezone.utc)})
        raise
