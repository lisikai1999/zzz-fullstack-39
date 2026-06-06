import json

import redis.asyncio as aioredis
from models.tenant import Tenant
from config import settings
from quota.concurrency import ConcurrencyTracker

ACTIVE_TENANTS_SET = "gateway:active_tenant_ids"
CAPACITY_KEY = "gateway:capacity"
DEFAULT_CAPACITY = 1000


class WeightedFairScheduler:
    """
    Admission control based on real-time concurrent connection count.
    Uses ConcurrencyTracker (sorted set + Lua) for leak-proof counting.
    Under overload, uses deterministic weighted fair share.
    """

    def __init__(self, redis: aioredis.Redis):
        self.redis = redis
        self.overload_threshold = settings.overload_threshold
        self.tracker = ConcurrencyTracker(redis)
        self._initialized = False

    async def _ensure_init(self):
        if not self._initialized:
            await self.tracker.init()
            self._initialized = True

    async def acquire(self, tenant_id: str | None = None) -> str:
        """Acquire a concurrency slot. Returns a token for release."""
        await self._ensure_init()
        token = await self.tracker.acquire(tenant_id)
        if tenant_id:
            await self.redis.sadd(ACTIVE_TENANTS_SET, tenant_id)
        return token

    async def release(self, token: str, tenant_id: str | None = None):
        """Release a concurrency slot by token. Idempotent and crash-safe."""
        await self._ensure_init()
        await self.tracker.release(token, tenant_id)
        if tenant_id:
            count = await self.tracker.get_tenant_count(tenant_id)
            if count == 0:
                await self.redis.srem(ACTIVE_TENANTS_SET, tenant_id)

    async def get_concurrency(self) -> int:
        await self._ensure_init()
        return await self.tracker.get_global_count()

    async def get_capacity(self) -> int:
        val = await self.redis.get(CAPACITY_KEY)
        return int(val) if val else DEFAULT_CAPACITY

    async def should_admit(self, tenant: Tenant) -> bool:
        await self._ensure_init()
        concurrency = await self.get_concurrency()
        capacity = await self.get_capacity()
        load_ratio = concurrency / max(1, capacity)

        if load_ratio < self.overload_threshold:
            return True

        tenant_share = await self._compute_entitled_share(tenant)
        tenant_usage = await self.tracker.get_tenant_count(tenant.id)

        overload_severity = (load_ratio - self.overload_threshold) / (1.0 - self.overload_threshold)
        entitled_slots = tenant_share * capacity * (1.0 - overload_severity * 0.5)

        return tenant_usage < entitled_slots

    async def _compute_entitled_share(self, tenant: Tenant) -> float:
        cached = await self.redis.get("gateway:total_weight")
        if cached:
            total_weight = float(cached)
        else:
            total_weight = await self._compute_total_weight()
            await self.redis.set("gateway:total_weight", str(total_weight), ex=5)

        if total_weight == 0:
            return 1.0
        return tenant.priority.value / total_weight

    async def _compute_total_weight(self) -> float:
        active_ids = await self.redis.smembers(ACTIVE_TENANTS_SET)
        if not active_ids:
            return float(DEFAULT_CAPACITY)

        pipe = self.redis.pipeline()
        for tid in active_ids:
            pipe.get(f"tenant:config:{tid}")
        results = await pipe.execute()

        total = 0.0
        for data in results:
            if data:
                tenant_data = json.loads(data)
                total += tenant_data.get("priority", 5)

        return total if total > 0 else float(DEFAULT_CAPACITY)
