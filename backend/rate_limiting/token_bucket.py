import time
from pathlib import Path
from typing import Tuple

import redis.asyncio as aioredis
from rate_limiting.base import RateLimiter

LUA_PATH = Path(__file__).parent / "lua" / "token_bucket.lua"


class TokenBucketLimiter(RateLimiter):
    def __init__(self, redis: aioredis.Redis, capacity: int, refill_rate: float):
        super().__init__(redis)
        self.capacity = capacity
        self.refill_rate = refill_rate

    async def init(self):
        script = LUA_PATH.read_text()
        await self.load_script(script)

    async def is_allowed(self, route_id: str, client_id: str) -> Tuple[bool, int]:
        now = time.time()
        key = f"rate_limit:tb:{route_id}:{client_id}"
        result = await self._eval(
            [key],
            [now, self.capacity, self.refill_rate],
        )
        return bool(result[0]), int(result[1])
