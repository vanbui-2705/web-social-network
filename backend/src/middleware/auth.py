"""Auth middleware - JWT token verification"""
from fastapi import HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from src.config.security import decode_token
from src.config.database import get_db

security = HTTPBearer()


async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials
    payload = decode_token(token)
    if payload is None or payload.get("type") != "access":
        raise HTTPException(status_code=401, detail="Invalid token")
    db_user = await get_db().user.find_unique(where={"id": payload.get("sub")})
    if not db_user or not db_user.isActive:
        raise HTTPException(status_code=401, detail="User is inactive")
    return payload
