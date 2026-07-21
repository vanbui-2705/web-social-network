"""Human-reviewed AI suggestions and structured classifications."""
import json

from fastapi import APIRouter, Depends, HTTPException
from openai import AsyncOpenAI
from pydantic import BaseModel, Field

from src.api.routes.videos import resolve_channel
from src.config.database import get_db
from src.config.settings import settings
from src.middleware.rbac import require_permission

router = APIRouter()


class CommentSuggestionBody(BaseModel): comment_id: str; tone: str = "friendly"; language: str = "vi"
class ConversationSuggestionBody(BaseModel): conversation_id: str; tone: str = "friendly"; language: str = "vi"
class ClassificationBody(BaseModel): comment_id: str | None = None; message_id: str | None = None
class SummaryBody(BaseModel): conversation_id: str


async def _json_completion(system: str, content: str) -> dict:
    if not settings.openai_api_key: raise HTTPException(503, "OpenAI is not configured")
    try:
        response = await AsyncOpenAI(api_key=settings.openai_api_key, timeout=20).chat.completions.create(
            model=settings.openai_model, temperature=0.2, response_format={"type": "json_object"},
            messages=[{"role": "system", "content": system}, {"role": "user", "content": content}],
        )
        return json.loads(response.choices[0].message.content or "{}")
    except (ValueError, json.JSONDecodeError) as exc: raise HTTPException(502, "AI returned invalid structured output") from exc
    except Exception as exc: raise HTTPException(502, "AI provider request failed") from exc


@router.post("/comment-suggestions")
async def comment_suggestions(body: CommentSuggestionBody, user=Depends(require_permission("comments.write"))):
    comment = await get_db().comment.find_unique(where={"id": body.comment_id})
    if not comment: raise HTTPException(404, "Comment not found")
    await resolve_channel(user["sub"], comment.channelId)
    result = await _json_completion("Return JSON with a suggestions array of 1-3 concise replies. Never claim an action was completed.",
                                    f"Language: {body.language}; tone: {body.tone}; customer comment: {comment.text}")
    suggestions = [str(x)[:500] for x in result.get("suggestions", [])][:3]
    if not suggestions: raise HTTPException(502, "AI returned no suggestions")
    return {"suggestions": suggestions, "auto_sent": False}


@router.post("/conversation-suggestions")
async def conversation_suggestions(body: ConversationSuggestionBody, user=Depends(require_permission("messages.write"))):
    conv = await get_db().conversation.find_unique(where={"id": body.conversation_id})
    if not conv: raise HTTPException(404, "Conversation not found")
    await resolve_channel(user["sub"], conv.channelId)
    rows = await get_db().message.find_many(where={"conversationId": conv.id}, order={"createdAt": "desc"}, take=20)
    transcript = "\n".join(f"{getattr(x.direction, 'value', x.direction)}: {x.text or '[attachment]'}" for x in reversed(rows))
    result = await _json_completion("Return JSON with a suggestions array of 1-3 concise support replies.", f"Language: {body.language}; tone: {body.tone}\n{transcript}")
    return {"suggestions": [str(x)[:2000] for x in result.get("suggestions", [])][:3], "auto_sent": False}


@router.post("/classifications")
async def classify(body: ClassificationBody, user=Depends(require_permission("comments.write"))):
    if bool(body.comment_id) == bool(body.message_id): raise HTTPException(422, "Provide exactly one comment_id or message_id")
    db = get_db(); text = ""; channel_id = None
    if body.comment_id:
        row = await db.comment.find_unique(where={"id": body.comment_id}); channel_id = row.channelId if row else None; text = row.text if row else ""
    else:
        row = await db.message.find_unique(where={"id": body.message_id}); channel_id = row.channelId if row else None; text = row.text or "" if row else ""
    if not row: raise HTTPException(404, "Content not found")
    await resolve_channel(user["sub"], channel_id)
    result = await _json_completion("Classify as spam, question, complaint, praise, or lead. Return JSON: category, scores object, summary.", text)
    category = result.get("category")
    if category not in {"spam", "question", "complaint", "praise", "lead"}: raise HTTPException(502, "AI returned invalid category")
    saved = await db.aiclassification.create(data={"commentId": body.comment_id, "messageId": body.message_id,
        "category": category, "scores": json.dumps(result.get("scores", {})), "summary": str(result.get("summary", ""))[:500]})
    return {"id": saved.id, "category": category, "scores": result.get("scores", {}), "summary": saved.summary}


@router.post("/conversation-summaries")
async def conversation_summary(body: SummaryBody, user=Depends(require_permission("messages.read"))):
    conv = await get_db().conversation.find_unique(where={"id": body.conversation_id})
    if not conv: raise HTTPException(404, "Conversation not found")
    await resolve_channel(user["sub"], conv.channelId)
    rows = await get_db().message.find_many(where={"conversationId": conv.id}, order={"createdAt": "asc"}, take=100)
    result = await _json_completion("Return JSON with summary and action_items array.", "\n".join((x.text or "[attachment]") for x in rows))
    return {"summary": str(result.get("summary", ""))[:2000], "action_items": result.get("action_items", [])[:10]}


@router.get("/settings")
async def ai_settings(user=Depends(require_permission("reports.read"))):
    return {"provider": "openai", "model": settings.openai_model, "configured": bool(settings.openai_api_key),
            "policy": {"auto_send": False, "max_suggestions": 3}}
