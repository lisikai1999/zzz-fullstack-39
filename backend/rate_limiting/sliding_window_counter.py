import time
import math
from pathlib import Path
from typing import Tuple

import redis.asyncio as aioredis
from rate_limiting.base import RateLimiter

LUA_PATH = Path(__file__).parent / "lua" / "sliding_window_counter.lua"


class SlidingWindowCounterLimiter(RateLimiter):
    def __init__(self, redis: aioredis.Redis, max_requests: int, window_seconds: int):
        super().__init__(redis)
        self.max_requests = max_requests
        self.window_seconds = window_seconds

    async def init(self):
        script = LUA_PATH.read_text()
        await self.load_script(script)

    async def is_allowed(self, route_id: str, client_id: str) -> Tuple[bool, int]:
        now = time.time()
        window_n = math.floor(now / self.window_seconds)
        prev_key = f"rate_limit:swc:{route_id}:{client_id}:{window_n - 1}"
        curr_key = f"rate_limit:swc:{route_id}:{client_id}:{window_n}"
        result = await self._eval(
            [prev_key, curr_key],
            [now, self.window_seconds, self.max_requests],
        )
        return bool(result[0]), int(result[1])
