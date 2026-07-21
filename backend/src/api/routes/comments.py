"""Unified comment moderation and provider-backed replies."""
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field

from src.api.routes.videos import resolve_channel
from src.config.credentials import decrypt_credential
from src.config.database import get_db
from src.middleware.rbac import require_permission
from src.services.threads import ThreadsApiClient, ThreadsApiError

router = APIRouter()


class ReplyBody(BaseModel):
    text: str = Field(min_length=1, max_length=500)


class BulkReplyBody(BaseModel):
    comment_ids: list[str] = Field(min_length=1, max_length=50)
    text: str = Field(min_length=1, max_length=500)


async def _serialize(comment):
    db = get_db()
    replies = await db.commentreply.find_many(where={"commentId": comment.id}, order={"createdAt": "asc"})
    classification = await db.aiclassification.find_first(where={"commentId": comment.id}, order={"createdAt": "desc"})
    return {
        "id": comment.id, "channel_id": comment.channelId, "platform": str(getattr(comment.platform, "value", comment.platform)),
        "platform_id": comment.platformId, "text": comment.text, "author_username": comment.authorUsername,
        "author_avatar": comment.authorAvatar, "is_flagged": comment.isFlagged, "is_hidden": comment.isHidden,
        "is_liked": comment.isLiked, "created_at": comment.createdAt,
        "classification": None if not classification else {"category": classification.category, "scores": classification.scores, "summary": classification.summary},
        "replies": [{"id": x.id, "text": x.text, "status": str(getattr(x.status, "value", x.status)), "sent_at": x.sentAt, "failed_reason": x.failedReason} for x in replies],
    }


async def _owned_comment(comment_id: str, user_id: str):
    comment = await get_db().comment.find_unique(where={"id": comment_id})
    if not comment:
        raise HTTPException(404, "Comment not found")
    await resolve_channel(user_id, comment.channelId)
    return comment


@router.get("")
async def list_comments(channel_id: str | None = None, platform: str | None = None, flagged: bool | None = None,
                        unreplied: bool = False, page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100),
                        user=Depends(require_permission("comments.read"))):
    channel = await resolve_channel(user["sub"], channel_id)
    where = {"channelId": channel.id, "isDeleted": False}
    if platform:
        if platform not in {"tiktok", "threads"}: raise HTTPException(422, "Unsupported platform")
        where["platform"] = platform
    if flagged is not None: where["isFlagged"] = flagged
    if unreplied: where["reply"] = {"none": {"status": "sent"}}
    db = get_db(); total = await db.comment.count(where=where)
    rows = await db.comment.find_many(where=where, order={"createdAt": "desc"}, skip=(page-1)*page_size, take=page_size)
    return {"items": [await _serialize(x) for x in rows], "page": page, "page_size": page_size, "total": total}


@router.get("/{comment_id}")
async def get_comment(comment_id: str, user=Depends(require_permission("comments.read"))):
    return await _serialize(await _owned_comment(comment_id, user["sub"]))


async def _send_reply(comment, text: str):
    db = get_db()
    reply = await db.commentreply.create(data={"commentId": comment.id, "accountId": comment.accountId, "text": text})
    if str(getattr(comment.platform, "value", comment.platform)) != "threads":
        await db.commentreply.update(where={"id": reply.id}, data={"status": "failed", "failedReason": "provider_feature_unsupported"})
        raise HTTPException(501, "Reply is not available for this provider integration")
    account = await db.account.find_unique(where={"id": comment.accountId})
    try:
        result = await ThreadsApiClient().reply(decrypt_credential(account.accessToken), comment.platformId, text)
    except (ThreadsApiError, ValueError) as exc:
        await db.commentreply.update(where={"id": reply.id}, data={"status": "failed", "failedReason": str(exc)[:1000]})
        raise HTTPException(502, "Provider rejected the reply") from exc
    sent = await db.commentreply.update(where={"id": reply.id}, data={"status": "sent", "sentAt": datetime.now(timezone.utc)})
    return {"id": sent.id, "status": "sent", "provider_id": result.get("id")}


@router.post("/{comment_id}/replies", status_code=201)
async def reply_to_comment(comment_id: str, body: ReplyBody, user=Depends(require_permission("comments.write"))):
    return await _send_reply(await _owned_comment(comment_id, user["sub"]), body.text)


@router.post("/bulk-replies", status_code=207)
async def bulk_replies(body: BulkReplyBody, user=Depends(require_permission("comments.write"))):
    results = []
    for comment_id in body.comment_ids:
        try:
            result = await _send_reply(await _owned_comment(comment_id, user["sub"]), body.text)
            results.append({"comment_id": comment_id, **result})
        except HTTPException as exc:
            results.append({"comment_id": comment_id, "status": "failed", "error": exc.detail})
    return {"items": results, "total": len(results)}


@router.delete("/{comment_id}", status_code=204)
async def delete_comment(comment_id: str, user=Depends(require_permission("comments.write"))):
    comment = await _owned_comment(comment_id, user["sub"])
    if str(getattr(comment.platform, "value", comment.platform)) != "threads":
        raise HTTPException(501, "Delete is not available for this provider integration")
    account = await get_db().account.find_unique(where={"id": comment.accountId})
    try: await ThreadsApiClient().delete_post(decrypt_credential(account.accessToken), comment.platformId)
    except (ThreadsApiError, ValueError) as exc: raise HTTPException(502, "Provider rejected the delete") from exc
    await get_db().comment.update(where={"id": comment.id}, data={"isDeleted": True})
