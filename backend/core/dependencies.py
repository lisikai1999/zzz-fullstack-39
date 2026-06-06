from fastapi import Header, HTTPException
from typing import Optional
import json

from core.redis import get_redis
from config import settings


async def get_tenant_by_api_key(x_api_key: Optional[str] = Header(None)):
    if not x_api_key:
        return None
    r = await get_redis()
    tenant_data = await r.get(f"tenant:key:{x_api_key}")
    if not tenant_data:
        return None
    return json.loads(tenant_data)


async def require_admin(authorization: Optional[str] = Header(None)):
    """Dependency that protects management endpoints with a bearer token."""
    if not authorization:
        raise HTTPException(status_code=401, detail="Authorization header required")
    scheme, _, token = authorization.partition(" ")
    if scheme.lower() != "bearer" or not token:
        raise HTTPException(status_code=401, detail="Invalid authorization format. Use: Bearer <token>")
    if token != settings.admin_token:
        raise HTTPException(status_code=403, detail="Invalid admin token")
    return True
