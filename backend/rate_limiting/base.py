from abc import ABC, abstractmethod
from typing import Tuple
import redis.asyncio as aioredis


class RateLimiter(ABC):
    def __init__(self, redis: aioredis.Redis):
        self.redis = redis
        self._script_sha: str | None = None

    async def load_script(self, script: str):
        self._script_sha = await self.redis.script_load(script)

    async def _eval(self, keys: list[str], args: list) -> list:
        return await self.redis.evalsha(self._script_sha, len(keys), *keys, *args)

    @abstractmethod
    async def is_allowed(self, route_id: str, client_id: str) -> Tuple[bool, int]:
        """Returns (allowed, remaining_requests)."""
        ...
