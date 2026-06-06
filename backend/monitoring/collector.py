import time
import redis.asyncio as aioredis
from config import settings


class MetricsCollector:
    def __init__(self, redis: aioredis.Redis):
        self.redis = redis
        self.stream_key = settings.monitoring_stream_key

    async def record_request(self, route_id: str, tenant_id: str, status_code: int, latency_ms: float):
        await self.redis.xadd(
            self.stream_key,
            {
                "type": "request",
                "route_id": route_id,
                "tenant_id": tenant_id or "",
                "status_code": str(status_code),
                "latency_ms": str(round(latency_ms, 2)),
                "timestamp": str(time.time()),
            },
            maxlen=settings.monitoring_stream_maxlen,
        )
        await self._increment_counters(route_id, tenant_id, status_code)

    async def record_rejection(self, route_id: str, tenant_id: str, reason: str):
        await self.redis.xadd(
            self.stream_key,
            {
                "type": "rejection",
                "route_id": route_id,
                "tenant_id": tenant_id or "",
                "reason": reason,
                "status_code": "429",
                "latency_ms": "0",
                "timestamp": str(time.time()),
            },
            maxlen=settings.monitoring_stream_maxlen,
        )
        now_bucket = int(time.time()) // 10
        await self.redis.hincrby(f"metrics:rejections:{now_bucket}", route_id or "total", 1)
        await self.redis.expire(f"metrics:rejections:{now_bucket}", 600)

    async def _increment_counters(self, route_id: str, tenant_id: str, status_code: int):
        now_bucket = int(time.time()) // 10
        await self.redis.hincrby(f"metrics:requests:{now_bucket}", "total", 1)
        await self.redis.expire(f"metrics:requests:{now_bucket}", 600)
        if route_id:
            await self.redis.hincrby(f"metrics:requests:{now_bucket}", route_id, 1)
