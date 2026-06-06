import json
import asyncio
import time
from typing import AsyncGenerator

import redis.asyncio as aioredis
from config import settings


class SSEPublisher:
    def __init__(self, redis: aioredis.Redis):
        self.redis = redis
        self.stream_key = settings.monitoring_stream_key

    async def stream_events(self, last_id: str = "$") -> AsyncGenerator[dict, None]:
        while True:
            try:
                events = await self.redis.xread(
                    {self.stream_key: last_id},
                    count=100,
                    block=1000,
                )
                if events:
                    for stream_name, messages in events:
                        for msg_id, fields in messages:
                            last_id = msg_id
                            yield fields
                else:
                    yield {"type": "heartbeat", "timestamp": str(time.time())}
            except Exception:
                await asyncio.sleep(1)
