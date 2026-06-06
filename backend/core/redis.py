import redis.asyncio as aioredis
from config import settings

pool: aioredis.Redis | None = None


async def get_redis() -> aioredis.Redis:
    global pool
    if pool is None:
        pool = aioredis.from_url(
            settings.redis_url,
            decode_responses=True,
            max_connections=20,
        )
    return pool


async def close_redis():
    global pool
    if pool:
        await pool.aclose()
        pool = None
