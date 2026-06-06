import time
from typing import Optional
import redis.asyncio as aioredis


class MetricsAggregator:
    def __init__(self, redis: aioredis.Redis):
        self.redis = redis

    async def get_summary(self, window_seconds: int = 60) -> dict:
        now = int(time.time())
        now_bucket = now // 10
        buckets_to_check = window_seconds // 10

        total_requests = 0
        total_rejections = 0
        latencies = []

        for i in range(buckets_to_check):
            bucket = now_bucket - i
            req_count = await self.redis.hget(f"metrics:requests:{bucket}", "total")
            if req_count:
                total_requests += int(req_count)
            rej_count = await self.redis.hget(f"metrics:rejections:{bucket}", "total")
            if rej_count:
                total_rejections += int(rej_count)

        rejection_rate = total_rejections / max(1, total_requests + total_rejections)
        rps = total_requests / max(1, window_seconds)

        return {
            "total_requests": total_requests,
            "total_rejections": total_rejections,
            "rejection_rate": round(rejection_rate, 4),
            "requests_per_second": round(rps, 2),
            "window_seconds": window_seconds,
            "timestamp": now,
        }

    async def get_time_series(self, window_seconds: int = 300) -> list[dict]:
        now = int(time.time())
        now_bucket = now // 10
        buckets_to_check = window_seconds // 10
        series = []

        for i in range(buckets_to_check - 1, -1, -1):
            bucket = now_bucket - i
            req_count = int(await self.redis.hget(f"metrics:requests:{bucket}", "total") or 0)
            rej_count = int(await self.redis.hget(f"metrics:rejections:{bucket}", "total") or 0)
            series.append({
                "timestamp": bucket * 10,
                "requests": req_count,
                "rejections": rej_count,
            })

        return series
