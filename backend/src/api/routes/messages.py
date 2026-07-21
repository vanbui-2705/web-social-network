"""Unified inbox over normalized conversations and messages."""
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field

from src.api.routes.videos import resolve_channel
from src.config.database import get_db
from src.middleware.rbac import require_permission

router = APIRouter()


class MessageBody(BaseModel):
    text: str = Field(min_length=1, max_length=2000)


async def _owned(conversation_id: str, user_id: str):
    row = await get_db().conversation.find_unique(where={"id": conversation_id})
    if not row: raise HTTPException(404, "Conversation not found")
    await resolve_channel(user_id, row.channelId)
    return row


def _conversation(row):
    return {"id": row.id, "channel_id": row.channelId, "platform": str(getattr(row.platform, "value", row.platform)),
            "participant_uid": row.participantUid, "participant_name": row.participantName,
            "participant_avatar": row.participantAvatar, "last_message_at": row.lastMessageAt, "unread_count": row.unreadCount}


def _message(row):
    return {"id": row.id, "message_id": row.messageId, "direction": str(getattr(row.direction, "value", row.direction)),
            "text": row.text, "attachments": row.attachments, "read_at": row.readAt, "created_at": row.createdAt,
            "is_flagged": row.isFlagged}


@router.get("/conversations")
async def conversations(channel_id: str | None = None, unread_only: bool = False, page: int = Query(1, ge=1),
                        page_size: int = Query(30, ge=1, le=100), user=Depends(require_permission("messages.read"))):
    channel = await resolve_channel(user["sub"], channel_id); where = {"channelId": channel.id}
    if unread_only: where["unreadCount"] = {"gt": 0}
    db = get_db(); total = await db.conversation.count(where=where)
    rows = await db.conversation.find_many(where=where, order={"lastMessageAt": "desc"}, skip=(page-1)*page_size, take=page_size)
    return {"items": [_conversation(x) for x in rows], "page": page, "page_size": page_size, "total": total}


@router.get("/conversations/{conversation_id}")
async def conversation(conversation_id: str, user=Depends(require_permission("messages.read"))):
    return _conversation(await _owned(conversation_id, user["sub"]))


@router.get("/conversations/{conversation_id}/messages")
async def messages(conversation_id: str, before: str | None = None, limit: int = Query(50, ge=1, le=100),
                   user=Depends(require_permission("messages.read"))):
    row = await _owned(conversation_id, user["sub"]); where = {"conversationId": row.id}
    if before:
        cursor = await get_db().message.find_unique(where={"id": before})
        if not cursor or cursor.conversationId != row.id: raise HTTPException(422, "Invalid cursor")
        where["createdAt"] = {"lt": cursor.createdAt}
    records = await get_db().message.find_many(where=where, order={"createdAt": "desc"}, take=limit)
    return {"items": [_message(x) for x in reversed(records)], "next_cursor": records[-1].id if len(records) == limit else None}


@router.post("/conversations/{conversation_id}/messages", status_code=501)
async def send_message(conversation_id: str, body: MessageBody, user=Depends(require_permission("messages.write"))):
    await _owned(conversation_id, user["sub"])
    raise HTTPException(501, "Direct messaging is not supported by the connected provider APIs")


@router.post("/conversations/{conversation_id}/read")
async def mark_read(conversation_id: str, user=Depends(require_permission("messages.write"))):
    row = await _owned(conversation_id, user["sub"]); now = datetime.now(timezone.utc); db = get_db()
    await db.message.update_many(where={"conversationId": row.id, "direction": "inbound", "readAt": None}, data={"readAt": now})
    await db.conversation.update(where={"id": row.id}, data={"unreadCount": 0})
    return {"status": "read", "read_at": now}
