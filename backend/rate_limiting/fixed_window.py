import time
import math
from pathlib import Path
from typing import Tuple

import redis.asyncio as aioredis
from rate_limiting.base import RateLimiter

LUA_PATH = Path(__file__).parent / "lua" / "fixed_window.lua"


class FixedWindowLimiter(RateLimiter):
    def __init__(self, redis: aioredis.Redis, max_requests: int, window_seconds: int):
        super().__init__(redis)
        self.max_requests = max_requests
        self.window_seconds = window_seconds

    async def init(self):
        script = LUA_PATH.read_text()
        await self.load_script(script)

    async def is_allowed(self, route_id: str, client_id: str) -> Tuple[bool, int]:
        now = time.time()
        window_number = math.floor(now / self.window_seconds)
        key = f"rate_limit:fw:{route_id}:{client_id}:{window_number}"
        result = await self._eval(
            [key],
            [self.max_requests, self.window_seconds],
        )
        return bool(result[0]), int(result[1])
