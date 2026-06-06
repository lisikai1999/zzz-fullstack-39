"""
Atomic concurrency tracking via Redis sorted sets + Lua scripts.
Each in-flight request registers a unique token with an expiry timestamp as score.
Expired entries are pruned on every acquire, preventing counter leaks on crash.
"""
import time
import uuid
from pathlib import Path

import redis.asyncio as aioredis

ACQUIRE_LUA = Path(__file__).parent / "lua" / "concurrency_acquire.lua"
RELEASE_LUA = Path(__file__).parent / "lua" / "concurrency_release.lua"

GLOBAL_KEY = "gateway:connections"
DEFAULT_TTL = 60  # Max seconds a request can be in-flight before auto-cleanup


class ConcurrencyTracker:
    def __init__(self, redis: aioredis.Redis, ttl: int = DEFAULT_TTL):
        self.redis = redis
        self.ttl = ttl
        self._acquire_sha: str | None = None
        self._release_sha: str | None = None

    async def init(self):
        self._acquire_sha = await self.redis.script_load(ACQUIRE_LUA.read_text())
        self._release_sha = await self.redis.script_load(RELEASE_LUA.read_text())

    def _tenant_key(self, tenant_id: str) -> str:
        return f"gateway:tenant_conn:{tenant_id}"

    async def acquire(self, tenant_id: str | None = None) -> str:
        """
        Register a new in-flight request. Returns a unique token that MUST be
        passed to release() when the request completes (success or failure).
        If the process crashes before release, the entry auto-expires after TTL.
        """
        token = uuid.uuid4().hex
        now = time.time()
        tenant_key = self._tenant_key(tenant_id) if tenant_id else f"{GLOBAL_KEY}:no_tenant"

        await self.redis.evalsha(
            self._acquire_sha,
            2,
            GLOBAL_KEY,
            tenant_key,
            token,
            now,
            self.ttl,
        )
        return token

    async def release(self, token: str, tenant_id: str | None = None):
        """Remove the token from tracking. Safe to call multiple times (idempotent)."""
        tenant_key = self._tenant_key(tenant_id) if tenant_id else f"{GLOBAL_KEY}:no_tenant"

        await self.redis.evalsha(
            self._release_sha,
            2,
            GLOBAL_KEY,
            tenant_key,
            token,
        )

    async def get_global_count(self) -> int:
        """Current number of in-flight requests (pruning expired first)."""
        now = time.time()
        await self.redis.zremrangebyscore(GLOBAL_KEY, "-inf", now)
        return await self.redis.zcard(GLOBAL_KEY)

    async def get_tenant_count(self, tenant_id: str) -> int:
        """Current number of in-flight requests for a specific tenant."""
        key = self._tenant_key(tenant_id)
        now = time.time()
        await self.redis.zremrangebyscore(key, "-inf", now)
        return await self.redis.zcard(key)
