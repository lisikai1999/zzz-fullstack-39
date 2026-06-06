import time
import uuid
from pathlib import Path
from typing import Tuple

import redis.asyncio as aioredis
from rate_limiting.base import RateLimiter

LUA_PATH = Path(__file__).parent / "lua" / "sliding_window_log.lua"


class SlidingWindowLogLimiter(RateLimiter):
    def __init__(self, redis: aioredis.Redis, max_requests: int, window_seconds: int):
        super().__init__(redis)
        self.max_requests = max_requests
        self.window_seconds = window_seconds

    async def init(self):
        script = LUA_PATH.read_text()
        await self.load_script(script)

    async def is_allowed(self, route_id: str, client_id: str) -> Tuple[bool, int]:
        now_ms = int(time.time() * 1000)
        key = f"rate_limit:swl:{route_id}:{client_id}"
        request_id = f"{now_ms}:{uuid.uuid4().hex[:8]}"
        result = await self._eval(
            [key],
            [now_ms, self.window_seconds, self.max_requests, request_id],
        )
        return bool(result[0]), int(result[1])
