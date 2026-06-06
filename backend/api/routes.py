import json
import uuid
from fastapi import APIRouter, HTTPException
from core.redis import get_redis
from models.route import RouteConfig
from circuit_breaker.registry import invalidate as invalidate_circuit_breaker

router = APIRouter()


async def _bump_version(r):
    await r.incr("route:version")


@router.get("/")
async def list_routes():
    r = await get_redis()
    route_ids = await r.smembers("route:ids")
    if not route_ids:
        return []
    pipe = r.pipeline()
    for rid in route_ids:
        pipe.get(f"route:config:{rid}")
    results = await pipe.execute()
    return [json.loads(data) for data in results if data]


@router.post("/")
async def create_route(route: RouteConfig):
    r = await get_redis()
    route.id = str(uuid.uuid4())
    pipe = r.pipeline()
    pipe.set(f"route:config:{route.id}", route.model_dump_json())
    pipe.sadd("route:ids", route.id)
    await pipe.execute()
    await _bump_version(r)
    return route


@router.get("/{route_id}")
async def get_route(route_id: str):
    r = await get_redis()
    data = await r.get(f"route:config:{route_id}")
    if not data:
        raise HTTPException(status_code=404, detail="Route not found")
    return json.loads(data)


@router.put("/{route_id}")
async def update_route(route_id: str, route: RouteConfig):
    r = await get_redis()
    route.id = route_id
    pipe = r.pipeline()
    pipe.set(f"route:config:{route_id}", route.model_dump_json())
    pipe.sadd("route:ids", route_id)
    await pipe.execute()
    await _bump_version(r)
    invalidate_circuit_breaker(route_id)
    return route


@router.delete("/{route_id}")
async def delete_route(route_id: str):
    r = await get_redis()
    pipe = r.pipeline()
    pipe.delete(f"route:config:{route_id}")
    pipe.srem("route:ids", route_id)
    await pipe.execute()
    await _bump_version(r)
    invalidate_circuit_breaker(route_id)
    return {"status": "deleted"}
