import json
import uuid
import secrets
from datetime import datetime
from fastapi import APIRouter, HTTPException
from core.redis import get_redis
from models.tenant import Tenant

router = APIRouter()


@router.get("/")
async def list_tenants():
    r = await get_redis()
    tenant_ids = await r.smembers("tenant:ids")
    if not tenant_ids:
        return []
    pipe = r.pipeline()
    for tid in tenant_ids:
        pipe.get(f"tenant:config:{tid}")
    results = await pipe.execute()
    return [json.loads(data) for data in results if data]


@router.post("/")
async def create_tenant(tenant: Tenant):
    r = await get_redis()
    tenant.id = str(uuid.uuid4())
    if not tenant.api_key:
        tenant.api_key = secrets.token_hex(32)
    data = tenant.model_dump_json()
    pipe = r.pipeline()
    pipe.set(f"tenant:config:{tenant.id}", data)
    pipe.set(f"tenant:key:{tenant.api_key}", data)
    pipe.sadd("tenant:ids", tenant.id)
    await pipe.execute()
    return tenant


@router.get("/{tenant_id}")
async def get_tenant(tenant_id: str):
    r = await get_redis()
    data = await r.get(f"tenant:config:{tenant_id}")
    if not data:
        raise HTTPException(status_code=404, detail="Tenant not found")
    return json.loads(data)


@router.put("/{tenant_id}")
async def update_tenant(tenant_id: str, tenant: Tenant):
    r = await get_redis()
    old_data = await r.get(f"tenant:config:{tenant_id}")
    if old_data:
        old = json.loads(old_data)
        if old.get("api_key") != tenant.api_key:
            await r.delete(f"tenant:key:{old['api_key']}")
    tenant.id = tenant_id
    data = tenant.model_dump_json()
    pipe = r.pipeline()
    pipe.set(f"tenant:config:{tenant_id}", data)
    pipe.set(f"tenant:key:{tenant.api_key}", data)
    pipe.sadd("tenant:ids", tenant_id)
    await pipe.execute()
    return tenant


@router.delete("/{tenant_id}")
async def delete_tenant(tenant_id: str):
    r = await get_redis()
    data = await r.get(f"tenant:config:{tenant_id}")
    if data:
        tenant = json.loads(data)
        await r.delete(f"tenant:key:{tenant['api_key']}")
    pipe = r.pipeline()
    pipe.delete(f"tenant:config:{tenant_id}")
    pipe.srem("tenant:ids", tenant_id)
    await pipe.execute()
    return {"status": "deleted"}


@router.get("/{tenant_id}/usage")
async def get_tenant_usage(tenant_id: str):
    r = await get_redis()
    today = datetime.utcnow().strftime("%Y-%m-%d")
    month = datetime.utcnow().strftime("%Y-%m")
    daily_used = int(await r.get(f"quota:{tenant_id}:daily:{today}") or 0)
    monthly_used = int(await r.get(f"quota:{tenant_id}:monthly:{month}") or 0)
    return {
        "tenant_id": tenant_id,
        "daily_used": daily_used,
        "monthly_used": monthly_used,
        "date": today,
        "month": month,
    }
