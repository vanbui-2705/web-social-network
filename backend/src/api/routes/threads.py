"""Threads posts backed by normalized PostgreSQL data."""
from fastapi import APIRouter, Depends, HTTPException, Query

from src.api.routes.videos import resolve_channel
from src.config.database import get_db
from src.middleware.rbac import require_permission

router = APIRouter()


def stat_data(stat):
    return None if not stat else {"views":stat.views,"likes":stat.likeCount,"replies":stat.replyCount,"reposts":stat.repostCount,"quotes":stat.quoteCount,"shares":stat.shareCount,"fetched_at":stat.fetchedAt}


async def serialize(post):
    stat=await get_db().threadstats.find_first(where={"postId":post.id},order={"fetchedAt":"desc"})
    return {"id":post.id,"channel_id":post.channelId,"platform_id":post.platformId,"text":post.text,"media_urls":post.mediaUrls,"created_at":post.createdAt,"stats":stat_data(stat)}


@router.get("")
async def list_posts(channel_id:str|None=None,page:int=Query(1,ge=1),page_size:int=Query(20,ge=1,le=100),user=Depends(require_permission("threads.read"))):
    channel=await resolve_channel(user["sub"],channel_id); where={"channelId":channel.id,"isRemoved":False}; db=get_db()
    total=await db.threadpost.count(where=where); posts=await db.threadpost.find_many(where=where,order={"createdAt":"desc"},skip=(page-1)*page_size,take=page_size)
    return {"items":[await serialize(post) for post in posts],"page":page,"page_size":page_size,"total":total}


@router.get("/{post_id}")
async def get_post(post_id:str,user=Depends(require_permission("threads.read"))):
    post=await get_db().threadpost.find_unique(where={"id":post_id})
    if not post: raise HTTPException(404,"Thread post not found")
    await resolve_channel(user["sub"],post.channelId)
    result=await serialize(post)
    result["stats_history"]=[stat_data(item) for item in await get_db().threadstats.find_many(where={"postId":post.id},order={"fetchedAt":"asc"})]
    return result
